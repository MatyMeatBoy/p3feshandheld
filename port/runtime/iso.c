/* Minimal ISO 9660 reader for the disc image: root directory lookup. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#include "p3_runtime.h"

#define SECTOR 2048u

static int read_at(FILE *f, uint64_t off, void *buf, size_t n)
{
    if (fseeko(f, (off_t)off, SEEK_SET) != 0)
        return -1;
    return fread(buf, 1, n, f) == n ? 0 : -1;
}

static uint32_t le32(const uint8_t *p) { return p[0] | p[1] << 8 | p[2] << 16 | (uint32_t)p[3] << 24; }

int p3_iso_find(FILE *f, const char *name, uint32_t *lba, uint32_t *size)
{
    uint8_t pvd[SECTOR];
    if (read_at(f, 16ull * SECTOR, pvd, SECTOR) || memcmp(pvd + 1, "CD001", 5))
        return -1;
    uint32_t dir_lba = le32(pvd + 156 + 2), dir_size = le32(pvd + 156 + 10);
    uint8_t *dir = malloc(dir_size);
    if (!dir || read_at(f, (uint64_t)dir_lba * SECTOR, dir, dir_size)) {
        free(dir);
        return -1;
    }
    size_t nlen = strlen(name);
    for (uint32_t pos = 0; pos < dir_size;) {
        uint8_t len = dir[pos];
        if (!len) {
            pos = (pos / SECTOR + 1) * SECTOR;
            continue;
        }
        const uint8_t *rec = dir + pos;
        uint8_t name_len = rec[32];
        const char *rn = (const char *)rec + 33;
        if (name_len >= nlen && strncasecmp(rn, name, nlen) == 0 && (name_len == nlen || rn[nlen] == ';')) {
            *lba = le32(rec + 2);
            *size = le32(rec + 10);
            free(dir);
            return 0;
        }
        pos += len;
    }
    free(dir);
    return -1;
}

uint8_t *p3_iso_read_file(const char *iso, const char *name, size_t *size)
{
    FILE *f = fopen(iso, "rb");
    if (!f)
        return NULL;
    uint32_t lba, bytes;
    uint8_t *buf = NULL;
    if (p3_iso_find(f, name, &lba, &bytes) == 0 && (buf = malloc(bytes)) &&
        read_at(f, (uint64_t)lba * SECTOR, buf, bytes) == 0) {
        *size = bytes;
    } else {
        free(buf);
        buf = NULL;
    }
    fclose(f);
    return buf;
}
