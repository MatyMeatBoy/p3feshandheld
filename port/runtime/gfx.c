/* SDL2 + OpenGL ES 2 backend. GL entry points come from SDL_GL_GetProcAddress, so the binary
 * only links SDL2 (the firmware's on the consoles, Mesa's under qemu-arm). */
#include <SDL2/SDL.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#include "gfx.h"
#include "p3_runtime.h"

typedef unsigned int GLuint;
typedef int GLint;
typedef unsigned int GLenum;
typedef float GLfloat;
typedef int GLsizei;
typedef char GLchar;
typedef unsigned char GLboolean;
typedef unsigned int GLbitfield;

#define GL_COLOR_BUFFER_BIT 0x4000
#define GL_DEPTH_BUFFER_BIT 0x0100
#define GL_TRIANGLES 0x0004
#define GL_TRIANGLE_STRIP 0x0005
#define GL_TRIANGLE_FAN 0x0006
#define GL_LINES 0x0001
#define GL_FLOAT 0x1406
#define GL_UNSIGNED_BYTE 0x1401
#define GL_UNSIGNED_SHORT 0x1403
#define GL_VERTEX_SHADER 0x8B31
#define GL_FRAGMENT_SHADER 0x8B30
#define GL_TEXTURE_2D 0x0DE1
#define GL_RGBA 0x1908
#define GL_TEXTURE_MIN_FILTER 0x2801
#define GL_TEXTURE_MAG_FILTER 0x2800
#define GL_TEXTURE_WRAP_S 0x2802
#define GL_TEXTURE_WRAP_T 0x2803
#define GL_LINEAR 0x2601
#define GL_NEAREST 0x2600
#define GL_CLAMP_TO_EDGE 0x812F
#define GL_REPEAT 0x2901
#define GL_BLEND 0x0BE2
#define GL_SRC_ALPHA 0x0302
#define GL_ONE_MINUS_SRC_ALPHA 0x0303
#define GL_ONE 1
#define GL_ZERO 0
#define GL_DEPTH_TEST 0x0B71
#define GL_COMPILE_STATUS 0x8B81
#define GL_LINK_STATUS 0x8B82

#define GLF(ret, name, args) static ret (*name) args;
#define GL_FUNCS \
    GLF(void, glClearColor, (GLfloat, GLfloat, GLfloat, GLfloat)) \
    GLF(void, glClear, (GLbitfield)) \
    GLF(void, glViewport, (GLint, GLint, GLsizei, GLsizei)) \
    GLF(GLuint, glCreateShader, (GLenum)) \
    GLF(void, glShaderSource, (GLuint, GLsizei, const GLchar *const *, const GLint *)) \
    GLF(void, glCompileShader, (GLuint)) \
    GLF(void, glGetShaderiv, (GLuint, GLenum, GLint *)) \
    GLF(void, glGetShaderInfoLog, (GLuint, GLsizei, GLsizei *, GLchar *)) \
    GLF(GLuint, glCreateProgram, (void)) \
    GLF(void, glAttachShader, (GLuint, GLuint)) \
    GLF(void, glBindAttribLocation, (GLuint, GLuint, const GLchar *)) \
    GLF(void, glLinkProgram, (GLuint)) \
    GLF(void, glUseProgram, (GLuint)) \
    GLF(GLint, glGetUniformLocation, (GLuint, const GLchar *)) \
    GLF(void, glUniform1i, (GLint, GLint)) \
    GLF(void, glUniform1f, (GLint, GLfloat)) \
    GLF(void, glEnableVertexAttribArray, (GLuint)) \
    GLF(void, glVertexAttribPointer, (GLuint, GLint, GLenum, GLboolean, GLsizei, const void *)) \
    GLF(void, glDrawArrays, (GLenum, GLint, GLsizei)) \
    GLF(void, glDrawElements, (GLenum, GLsizei, GLenum, const void *)) \
    GLF(void, glGenTextures, (GLsizei, GLuint *)) \
    GLF(void, glDeleteTextures, (GLsizei, const GLuint *)) \
    GLF(void, glBindTexture, (GLenum, GLuint)) \
    GLF(void, glTexImage2D, (GLenum, GLint, GLint, GLsizei, GLsizei, GLint, GLenum, GLenum, const void *)) \
    GLF(void, glTexParameteri, (GLenum, GLenum, GLint)) \
    GLF(void, glEnable, (GLenum)) \
    GLF(void, glDisable, (GLenum)) \
    GLF(void, glBlendFunc, (GLenum, GLenum)) \
    GLF(void, glReadPixels, (GLint, GLint, GLsizei, GLsizei, GLenum, GLenum, void *))
GL_FUNCS
#undef GLF

static SDL_Window *window;
static int width = 640, height = 448;
static GLuint program, white_tex;
static GLint u_tex, u_scale;
static int opened;
static unsigned frames;

static const char *vs_src =
    "attribute vec4 a_pos; attribute vec4 a_col; attribute vec2 a_uv;\n"
    "varying vec4 v_col; varying vec2 v_uv; uniform vec2 u_scale;\n"
    "void main(){ v_col = a_col; v_uv = a_uv;\n"
    "  gl_Position = vec4(a_pos.x * u_scale.x - 1.0, 1.0 - a_pos.y * u_scale.y, 0.0, 1.0); }\n";
static const char *fs_src =
    "precision mediump float; varying vec4 v_col; varying vec2 v_uv; uniform sampler2D u_tex;\n"
    "void main(){ gl_FragColor = v_col * texture2D(u_tex, v_uv); }\n";

static GLuint compile(GLenum kind, const char *src)
{
    GLuint s = glCreateShader(kind);
    GLint ok = 0;
    glShaderSource(s, 1, &src, NULL);
    glCompileShader(s);
    glGetShaderiv(s, GL_COMPILE_STATUS, &ok);
    if (!ok) {
        char log[512];
        glGetShaderInfoLog(s, sizeof log, NULL, log);
        p3_fatal("gfx: shader: %s", log);
    }
    return s;
}

int gfx_open(void)
{
    if (opened)
        return 1;
    if (SDL_Init(SDL_INIT_VIDEO) != 0)
        p3_fatal("gfx: SDL_Init: %s", SDL_GetError());
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_ES);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 2);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 0);
    SDL_GL_SetAttribute(SDL_GL_DEPTH_SIZE, 16);
    SDL_DisplayMode dm;
    int fullscreen = getenv("P3_WINDOWED") == NULL && SDL_GetCurrentDisplayMode(0, &dm) == 0 && dm.w <= 1280;
    window = SDL_CreateWindow("Persona 3 FES", SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED,
                              fullscreen ? dm.w : 640, fullscreen ? dm.h : 448,
                              SDL_WINDOW_OPENGL | (fullscreen ? SDL_WINDOW_FULLSCREEN : 0));
    if (!window || !SDL_GL_CreateContext(window))
        p3_fatal("gfx: window/context: %s", SDL_GetError());
    SDL_GL_GetDrawableSize(window, &width, &height);
    SDL_GL_SetSwapInterval(1);
#define GLF(ret, name, args) name = (ret (*) args)SDL_GL_GetProcAddress(#name); if (!name) p3_fatal("gfx: missing %s", #name);
    GL_FUNCS
#undef GLF
    program = glCreateProgram();
    glAttachShader(program, compile(GL_VERTEX_SHADER, vs_src));
    glAttachShader(program, compile(GL_FRAGMENT_SHADER, fs_src));
    glBindAttribLocation(program, 0, "a_pos");
    glBindAttribLocation(program, 1, "a_col");
    glBindAttribLocation(program, 2, "a_uv");
    glLinkProgram(program);
    glUseProgram(program);
    u_tex = glGetUniformLocation(program, "u_tex");
    u_scale = glGetUniformLocation(program, "u_scale");
    glUniform1i(u_tex, 0);
    static const uint8_t white[4] = {255, 255, 255, 255};
    glGenTextures(1, &white_tex);
    glBindTexture(GL_TEXTURE_2D, white_tex);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, white);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
    glEnable(GL_BLEND);
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    opened = 1;
    p3_log("gfx: %dx%d GLES2", width, height);
    return 1;
}

void gfx_begin_frame(void)
{
    if (!opened)
        gfx_open();
    glViewport(0, 0, width, height);
}

void gfx_clear(uint8_t r, uint8_t g, uint8_t b, int color, int depth)
{
    if (!opened)
        return;
    glClearColor(r / 255.0f, g / 255.0f, b / 255.0f, 1.0f);
    glClear((color ? GL_COLOR_BUFFER_BIT : 0) | (depth ? GL_DEPTH_BUFFER_BIT : 0));
}

/* Writes the frame as a PPM when P3_DUMP_FRAME=n (frame number), for headless checks. */
static void maybe_dump(void)
{
    const char *want = getenv("P3_DUMP_FRAME");
    if (!want || (unsigned)atoi(want) != frames)
        return;
    uint8_t *px = malloc((size_t)width * height * 4);
    glReadPixels(0, 0, width, height, GL_RGBA, GL_UNSIGNED_BYTE, px);
    FILE *f = fopen("/tmp/p3fes-frame.ppm", "wb");
    if (f) {
        fprintf(f, "P6\n%d %d\n255\n", width, height);
        for (int y = height - 1; y >= 0; --y)
            for (int x = 0; x < width; ++x)
                fwrite(px + ((size_t)y * width + x) * 4, 1, 3, f);
        fclose(f);
        p3_log("gfx: frame %u written to /tmp/p3fes-frame.ppm", frames);
    }
    free(px);
}

void gfx_present(void)
{
    if (!opened)
        return;
    maybe_dump();
    SDL_GL_SwapWindow(window);
    SDL_Event ev;
    while (SDL_PollEvent(&ev))
        if (ev.type == SDL_QUIT)
            exit(0);
    if ((++frames % 300) == 0)
        p3_log("gfx: %u frames", frames);
}

/* ---- textures ---- */

struct tex_entry { void *raster; GLuint id; int dirty; };
static struct tex_entry textures[4096];
static void *current_raster;

static struct tex_entry *tex_find(void *raster, int create)
{
    unsigned h = ((uintptr_t)raster >> 4) & 4095;
    for (unsigned i = 0; i < 4096; ++i) {
        struct tex_entry *e = &textures[(h + i) & 4095];
        if (e->raster == raster)
            return e;
        if (!e->raster) {
            if (!create)
                return NULL;
            e->raster = raster;
            e->dirty = 1;
            return e;
        }
    }
    return NULL;
}

void gfx_texture_dirty(void *raster)
{
    struct tex_entry *e = tex_find(raster, 1);
    if (e)
        e->dirty = 1;
}

void gfx_texture_forget(void *raster)
{
    struct tex_entry *e = tex_find(raster, 0);
    if (e && opened && e->id)
        glDeleteTextures(1, &e->id);
    if (e)
        e->id = 0, e->dirty = 1;  /* slot stays as a tombstone-free reuse for the same pointer */
}

/* RwRaster fields used for upload: cpPixels/originalPixels, palette, width, height, depth, cFormat. */
static GLuint texture_for(void *raster)
{
    if (!raster)
        return white_tex;
    struct tex_entry *e = tex_find(raster, 1);
    if (!e)
        return white_tex;
    if (e->dirty) {
        const uint8_t *r = raster;
        const uint8_t *pixels = *(uint8_t *const *)(r + 0x24);
        const uint8_t *palette = *(uint8_t *const *)(r + 0x08);
        int32_t w = *(const int32_t *)(r + 0x0C), h = *(const int32_t *)(r + 0x10), depth = *(const int32_t *)(r + 0x14);
        if (!pixels || w <= 0 || h <= 0 || w > 2048 || h > 2048)
            return white_tex;
        uint8_t *rgba = malloc((size_t)w * h * 4);
        for (int i = 0; i < w * h; ++i) {
            const uint8_t *c;
            if (depth == 32)
                c = pixels + i * 4;
            else if (depth == 8 && palette)
                c = palette + pixels[i] * 4;
            else if (depth == 4 && palette)
                c = palette + ((pixels[i >> 1] >> ((i & 1) * 4)) & 15) * 4;
            else
                c = (const uint8_t[4]){255, 0, 255, 255};
            rgba[i * 4 + 0] = c[0];
            rgba[i * 4 + 1] = c[1];
            rgba[i * 4 + 2] = c[2];
            rgba[i * 4 + 3] = (uint8_t)(c[3] >= 0x80 ? 255 : c[3] * 2);  /* PS2 alpha: 0x80 = opaque */
        }
        if (!e->id)
            glGenTextures(1, &e->id);
        glBindTexture(GL_TEXTURE_2D, e->id);
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, rgba);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
        free(rgba);
        e->dirty = 0;
    }
    return e->id;
}

void gfx_render_state(int32_t state, intptr_t value)
{
    if (state == 1)  /* rwRENDERSTATETEXTURERASTER */
        current_raster = (void *)value;
}

/* RwSky2DVertex: screen x,y,z at 0x00, u,v at 0x10/0x14, colour RwRGBAReal at 0x20 (0..255). */
void gfx_im2d(int32_t prim, const void *vertices, int32_t count, const uint16_t *indices, int32_t nindices)
{
    if (!opened || count <= 0)
        return;
    static float pos[4096 * 2], col[4096 * 4], uv[4096 * 2];
    if (count > 4096)
        count = 4096;
    const uint8_t *v = vertices;
    for (int i = 0; i < count; ++i, v += 64) {
        const float *f = (const float *)v;
        pos[i * 2] = f[0];
        pos[i * 2 + 1] = f[1];
        uv[i * 2] = f[4];
        uv[i * 2 + 1] = f[5];
        for (int k = 0; k < 4; ++k)
            col[i * 4 + k] = f[8 + k] / (k == 3 ? 128.0f : 255.0f);
    }
    glUseProgram(program);
    {
        static void (*glUniform2f)(GLint, GLfloat, GLfloat);
        if (!glUniform2f)
            glUniform2f = (void (*)(GLint, GLfloat, GLfloat))SDL_GL_GetProcAddress("glUniform2f");
        glUniform2f(u_scale, 2.0f / 640.0f, 2.0f / 448.0f);
    }
    glBindTexture(GL_TEXTURE_2D, texture_for(current_raster));
    glEnableVertexAttribArray(0);
    glEnableVertexAttribArray(1);
    glEnableVertexAttribArray(2);
    glVertexAttribPointer(0, 2, GL_FLOAT, 0, 0, pos);
    glVertexAttribPointer(1, 4, GL_FLOAT, 0, 0, col);
    glVertexAttribPointer(2, 2, GL_FLOAT, 0, 0, uv);
    GLenum mode = prim == 3 ? GL_TRIANGLES : prim == 4 ? GL_TRIANGLE_STRIP : prim == 5 ? GL_TRIANGLE_FAN :
                  GL_LINES;
    if (indices && nindices > 0)
        glDrawElements(mode, nindices, GL_UNSIGNED_SHORT, indices);
    else
        glDrawArrays(mode, 0, count);
}
