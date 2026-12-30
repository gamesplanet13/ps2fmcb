from pathlib import Path
import sys, shutil
root=Path(sys.argv[1]).resolve()
here=Path(__file__).resolve().parent
def replace(file, old, new):
    p=root/file
    s=p.read_text()
    if s.count(old)!=1:
        raise RuntimeError(f"{file}: expected one occurrence {old!r}; found {s.count(old)}")
    p.write_text(s.replace(old,new,1))
replace('include/iosupport.h','    APP_MODE,','    APP_MODE,\n    PS1_MODE,')
replace('include/opl.h','extern int gAPPStartMode;','extern int gAPPStartMode;\nextern int gPS1StartMode;')
replace('include/dialogs.h','    CFG_APPMODE,','    CFG_APPMODE,\n    CFG_GP_PS1MODE,')
replace('src/opl.c','#include "include/appsupport.h"','#include "include/appsupport.h"\n#include "include/ps1support.h"')
replace('src/opl.c','int gAPPStartMode;','int gAPPStartMode;\nint gPS1StartMode;')
replace('src/opl.c','static opl_io_module_t list_support[MODE_COUNT];','''static opl_io_module_t list_support[MODE_COUNT];
item_list_t *oplPS1Device(int mode) {
    if (mode < BDM_MODE || mode > HDD_MODE) return NULL;
    item_list_t *s = list_support[mode].support;
    return (s && s->enabled) ? s : NULL;
}''')
replace('src/opl.c','        startMode = gAPPStartMode;','        startMode = gAPPStartMode;\n    else if (mode == PS1_MODE)\n        startMode = gPS1StartMode;')
replace('src/opl.c','    initSupport(appGetObject(0), APP_MODE, force_reinit);','    initSupport(appGetObject(0), APP_MODE, force_reinit);\n    initSupport(ps1GetObject(), PS1_MODE, force_reinit);')
replace('src/opl.c','    if (support && support->enabled) {\n        ioPutRequest(IO_MENU_UPDATE_DEFFERED, &support->mode);','    if (support && support->enabled) {\n        if (support->mode == PS1_MODE) ps1MarkDirty();\n        ioPutRequest(IO_MENU_UPDATE_DEFFERED, &support->mode);')
replace('src/opl.c','    if (!curMenu->current)\n        return;\n\n    item_list_t *support = curMenu->userdata;', '    if (!curMenu->current)\n        return;\n\n    item_list_t *support = curMenu->userdata;\n    if (support && support->mode == PS1_MODE) return;')
replace('src/opl.c','        if (mod->support->mode != APP_MODE)\n            shouldAppsUpdate = 1;','        if (mod->support->mode < APP_MODE) {\n            shouldAppsUpdate = 1;\n            ps1MarkDirty();\n        }')
replace('src/opl.c','            configGetInt(configOPL, CONFIG_OPL_ENABLE_COVERART, &gEnableArt);','''            configGetInt(configOPL, CONFIG_OPL_ENABLE_COVERART, &gEnableArt);
            int gpArtMigrated = 0;
            configGetInt(configOPL, "gp_coverart_fixed", &gpArtMigrated);
            if (!gpArtMigrated) gEnableArt = 1;''')
replace('src/opl.c','            configGetInt(configOPL, CONFIG_OPL_APP_MODE, &gAPPStartMode);','            configGetInt(configOPL, CONFIG_OPL_APP_MODE, &gAPPStartMode);\n            configGetInt(configOPL, "gp_ps1_mode", &gPS1StartMode);')
replace('src/opl.c','        configSetInt(configOPL, CONFIG_OPL_ENABLE_COVERART, gEnableArt);','        configSetInt(configOPL, CONFIG_OPL_ENABLE_COVERART, gEnableArt);\n        configSetInt(configOPL, "gp_coverart_fixed", 1);')
replace('src/opl.c','        configSetInt(configOPL, CONFIG_OPL_APP_MODE, gAPPStartMode);','        configSetInt(configOPL, CONFIG_OPL_APP_MODE, gAPPStartMode);\n        configSetInt(configOPL, "gp_ps1_mode", gPS1StartMode);')
replace('src/opl.c','gDefaultDevice > APP_MODE','gDefaultDevice > PS1_MODE')
replace('src/opl.c','    gEnableArt = 0;','    gEnableArt = 1;')
replace('src/opl.c','    gAPPStartMode = START_MODE_DISABLED;','    gAPPStartMode = START_MODE_DISABLED;\n    gPS1StartMode = START_MODE_MANUAL;')
replace('src/gui.c','    else\n        return APP_MODE;','    else if (deviceType == 4)\n        return PS1_MODE;\n    else\n        return APP_MODE;')
replace('src/gui.c','        case APP_MODE:\n            return 3;','        case APP_MODE:\n            return 3;\n        case PS1_MODE:\n            return 4;')
replace('src/gui.c','_l(_STR_APPS), NULL};','_l(_STR_APPS), _l(_STR_GP_PS1_GAMES), NULL};')
# Keep the main Settings dialog at its original height.
p=root/'src/dialogs.c'
s=p.read_text()
a=s.index('struct UIItem diaBlockDevicesConfig[] = {')
b=s.index('    // buttons',a)
s=s[:b]+'''    {UI_LABEL, 0, 1, 1, -1, -40, 0, {.label = {NULL, _STR_GP_PS1_GAMES}}},
    {UI_SPACER},
    {UI_ENUM, CFG_GP_PS1MODE, 1, 1, -1, 0, 0, {.intvalue = {0, 0}}},
    {UI_BREAK},

'''+s[b:]
p.write_text(s)
replace('src/gui.c','    diaSetInt(diaBlockDevicesConfig, CFG_ENABLEBDMHDD, gEnableBdmHDD);','''    diaSetInt(diaBlockDevicesConfig, CFG_ENABLEBDMHDD, gEnableBdmHDD);
    const char *ps1Modes[] = {_l(_STR_OFF), _l(_STR_MANUAL), _l(_STR_AUTO), NULL};
    diaSetEnum(diaBlockDevicesConfig, CFG_GP_PS1MODE, ps1Modes);
    diaSetInt(diaBlockDevicesConfig, CFG_GP_PS1MODE, gPS1StartMode);''')
replace('src/gui.c','        diaGetInt(diaBlockDevicesConfig, CFG_ENABLEBDMHDD, &gEnableBdmHDD);','''        diaGetInt(diaBlockDevicesConfig, CFG_ENABLEBDMHDD, &gEnableBdmHDD);
        diaGetInt(diaBlockDevicesConfig, CFG_GP_PS1MODE, &gPS1StartMode);''')
replace('Makefile','appsupport.o gui.o','appsupport.o ps1support.o gp_elfldr.o gui.o')
replace('Makefile','$(EE_ASM_DIR)ee_core.c:','''gp_elfldr/elfldr.elf: gp_elfldr/elfldr.c gp_elfldr/crt0.S gp_elfldr/linkfile
\t$(MAKE) -C gp_elfldr all

$(EE_ASM_DIR)gp_elfldr.c: gp_elfldr/elfldr.elf | $(EE_ASM_DIR)
\t$(BIN2C) $< $@ gp_elfldr_elf

$(EE_ASM_DIR)ee_core.c:''')
p=root/'lng_tmpl/_base.yml'
s=p.read_text()
if 'label: GP_PS1_GAMES' in s: raise RuntimeError('already applied')
p.write_text(s.rstrip()+'\n- label: GP_PS1_GAMES\n  string: PS1 Games\n')
shutil.copy(here/'ps1support.c',root/'src/ps1support.c')
p=root/'src/ps1support.c'
s=p.read_text()
old='''    const char *prefix=dev->itemGetPrefix(dev);
    if (!prefix || !*prefix) return;'''
new='''    char usbRoot[32];
    const char *prefix=dev->itemGetPrefix(dev);
    if (dev->mode < ETH_MODE) {
        bdm_device_data_t *bdm=dev->priv;
        if (!bdm || bdm->bdmDeviceType!=BDM_TYPE_USB) return;
        snprintf(usbRoot,sizeof(usbRoot),"mass%d:",dev->mode-BDM_MODE);
        prefix=usbRoot;
    }
    if (!prefix || !*prefix) return;'''
assert s.count(old)==1
p.write_text(s.replace(old,new))

shutil.copy(here/'ps1support.h',root/'include/ps1support.h')
shutil.copytree(here/'elfldr',root/'gp_elfldr',dirs_exist_ok=True)
from pathlib import Path
def apply_jpeg(root):
    p=Path(root)/'src/textures.c'
    code=p.read_text()
    code=code.replace('#include <png.h>','#include <png.h>\n#include <jpeglib.h>\n#include <setjmp.h>',1)
    start=code.index('int texDiscoverLoad(')
    code=code[:start]+r'''/* Restore JPEG artwork without changing the PNG loader. */
struct gp_jpeg_error {
    struct jpeg_error_mgr base;
    jmp_buf jump;
};
static void gpJpegError(j_common_ptr c) {
    struct gp_jpeg_error *e=(struct gp_jpeg_error *)c->err;
    longjmp(e->jump,1);
}
static int gpJpegLoad(GSTEXTURE *texture,const char *path) {
    texPrepare(texture);
    FILE *f=fopen(path,"rb");
    if (!f) return ERR_BAD_FILE;
    struct jpeg_decompress_struct *c=calloc(1,sizeof(*c));
    struct gp_jpeg_error *e=calloc(1,sizeof(*e));
    if (!c || !e) { free(c); free(e); fclose(f); return ERR_BAD_FILE; }
    c->err=jpeg_std_error(&e->base);
    e->base.error_exit=gpJpegError;
    if (setjmp(e->jump)) {
        jpeg_destroy_decompress(c);
        free(c); free(e); fclose(f); texFree(texture);
        return ERR_BAD_FILE;
    }
    jpeg_create_decompress(c);
    jpeg_stdio_src(c,f);
    jpeg_read_header(c,TRUE);
    c->out_color_space=JCS_RGB;
    jpeg_calc_output_dimensions(c);
    if (!c->output_width || !c->output_height ||
        texSizeValidate(c->output_width,c->output_height,GS_PSM_CT24)<0) {
        jpeg_destroy_decompress(c); free(c); free(e); fclose(f);
        return ERR_BAD_DIMENSION;
    }
    jpeg_start_decompress(c);
    if (c->output_components!=3) {
        jpeg_destroy_decompress(c); free(c); free(e); fclose(f);
        return ERR_BAD_FILE;
    }
    texture->Width=c->output_width; texture->Height=c->output_height;
    texture->PSM=GS_PSM_CT24;
    unsigned int bytes=gsKit_texture_size_ee(texture->Width,texture->Height,texture->PSM);
    texture->Mem=memalign(128,bytes);
    if (!texture->Mem) {
        jpeg_destroy_decompress(c); free(c); free(e); fclose(f);
        return ERR_BAD_FILE;
    }
    memset(texture->Mem,0,bytes);
    while(c->output_scanline<c->output_height) {
        JSAMPROW row=(unsigned char *)texture->Mem+c->output_scanline*c->output_width*3;
        if (jpeg_read_scanlines(c,&row,1)!=1) {
            jpeg_destroy_decompress(c); free(c); free(e); fclose(f); texFree(texture);
            return ERR_BAD_FILE;
        }
    }
    jpeg_finish_decompress(c);
    jpeg_destroy_decompress(c); free(c); free(e); fclose(f);
    return 0;
}
int texDiscoverLoad(GSTEXTURE *texture, const char *path, int texId)
{
    const char *extensions[]={"png","jpg","jpeg","PNG","JPG","JPEG"};
    char filePath[256];
    for (int i=0;i<6;i++) {
        int n = texId!=-1 ?
            snprintf(filePath,sizeof(filePath),"%s%s.%s",path,internalDefault[texId].name,extensions[i]) :
            snprintf(filePath,sizeof(filePath),"%s.%s",path,extensions[i]);
        if (n<0 || n>=sizeof(filePath)) continue;
        int fd=open(filePath,O_RDONLY);
        if (fd>=0) {
            close(fd);
            int rc=(i==0 || i==3)?texLoad(texture,filePath):gpJpegLoad(texture,filePath);
            if (rc>=0) return 0;
        }
    }
    return ERR_BAD_FILE;
}
'''
    p.write_text(code)
    m=Path(root)/'Makefile'
    s=m.read_text()
    if s.count('-lpng -lz')!=1: raise RuntimeError('jpeg link anchor')
    m.write_text(s.replace('-lpng -lz','-ljpeg -lpng -lz',1))

# Re-enable JPEG only after game launch is validated; avoid changes to GS textures in this regression build.
print('Port and artwork migration applied.')

# GP BDM startup recovery: fresh config and one-time migration from prior builds.
# Keep BDM/USB and MX4SIO enabled, so users are not stranded on the Apps page.
replace('src/opl.c', '    gDefaultDevice = APP_MODE;\n    gAutosort = 1;', '    gDefaultDevice = BDM_MODE;\n    gAutosort = 1;')
replace('src/opl.c', '    gBDMStartMode = START_MODE_DISABLED;', '    gBDMStartMode = START_MODE_AUTO;')
replace('src/opl.c', '    gEnableMX4SIO = 0;', '    gEnableMX4SIO = 1;')
replace('src/opl.c', '    gAutoRefresh = 0;', '    gAutoRefresh = 1;')
replace('src/opl.c', '            configGetInt(configOPL, CONFIG_OPL_ENABLE_MX4SIO, &gEnableMX4SIO);', '''            configGetInt(configOPL, CONFIG_OPL_ENABLE_MX4SIO, &gEnableMX4SIO);
            int gpBdmStartupV2 = 0;
            configGetInt(configOPL, "gp_bdm_startup_v2", &gpBdmStartupV2);
            if (!gpBdmStartupV2) {
                gBDMStartMode = START_MODE_AUTO;
                gEnableMX4SIO = 1;
                gDefaultDevice = BDM_MODE;
                gAutoRefresh = 1;
                if (gPS1StartMode == START_MODE_DISABLED)
                    gPS1StartMode = START_MODE_MANUAL;
            }''')
replace('src/opl.c', '        configSetInt(configOPL, CONFIG_OPL_ENABLE_MX4SIO, gEnableMX4SIO);', '''        configSetInt(configOPL, CONFIG_OPL_ENABLE_MX4SIO, gEnableMX4SIO);
        configSetInt(configOPL, "gp_bdm_startup_v2", 1);''')
replace('src/opl.c', '    if (gDefaultDevice < 0 || gDefaultDevice > PS1_MODE)\n        gDefaultDevice = APP_MODE;', '    if (gDefaultDevice < 0 || gDefaultDevice > PS1_MODE)\n        gDefaultDevice = BDM_MODE;')
print('BDM auto, MX4SIO, default device and old-settings migration enabled.')
