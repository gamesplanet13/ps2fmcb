#ifndef GP_PS1_SUPPORT_H
#define GP_PS1_SUPPORT_H
#include "include/iosupport.h"
item_list_t *ps1GetObject(void);
item_list_t *oplPS1Device(int mode);
void ps1MarkDirty(void);
#endif

