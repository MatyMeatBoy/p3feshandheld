#ifndef RWPLUGIN_H
#define RWPLUGIN_H

/* Address of the data a RenderWare plugin attaches to an object at a runtime offset. */
#define RWPLUGINOFFSET(_type, _base, _offset)     ((_type *)((unsigned char *)(_base) + (_offset)))

#endif /* RWPLUGIN_H */
