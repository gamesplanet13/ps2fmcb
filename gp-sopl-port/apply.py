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
replace('src/opl.c','    gAPPStartMode = START_MODE_DISABLED;','    gAPPStartMode = START_MODE_DISABLED;\n    gPS1StartMode = START_MODE_AUTO;')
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

# Set requested defaults without altering PS2 drivers.
for old,new in {
    'gDefaultDevice = APP_MODE;\n    gAutosort = 1;':'gDefaultDevice = BDM_MODE;\n    gAutosort = 1;',
    'gAutoRefresh = 0;':'gAutoRefresh = 1;',
    'gEnableDebug = 0;':'gEnableDebug = 1;',
    'gEnableSFX = 0;':'gEnableSFX = 1;',
    'gEnableBootSND = 0;':'gEnableBootSND = 1;',
    'gEnableBGM = 0;':'gEnableBGM = 1;',
    'gBDMStartMode = START_MODE_DISABLED;':'gBDMStartMode = START_MODE_AUTO;',
    'gEnableMX4SIO = 0;':'gEnableMX4SIO = 1;',
}.items():
    replace('src/opl.c','    '+old,'    '+new)
replace('src/opl.c', '    if (gDefaultDevice < 0 || gDefaultDevice > PS1_MODE)\n        gDefaultDevice = APP_MODE;', '    if (gDefaultDevice < 0 || gDefaultDevice > PS1_MODE)\n        gDefaultDevice = BDM_MODE;')
# Migrate only requested options once; explicit Save Changes persists marker.
replace('src/opl.c','            configGetStrCopy(configOPL, CONFIG_OPL_DEFAULT_BGM_PATH, gDefaultBGMPath, sizeof(gDefaultBGMPath));',"""            configGetStrCopy(configOPL, CONFIG_OPL_DEFAULT_BGM_PATH, gDefaultBGMPath, sizeof(gDefaultBGMPath));
            int gpSoplMigrated = 0;
            configGetInt(configOPL, "gp_sopl_defaults_v1", &gpSoplMigrated);
            if (!gpSoplMigrated) {
                gBDMStartMode = START_MODE_AUTO;
                gEnableMX4SIO = 1;
                gDefaultDevice = BDM_MODE;
                gPS1StartMode = START_MODE_AUTO;
                gAutoRefresh = 1;
                gEnableDebug = 1;
                gEnableArt = 1;
                gEnableSFX = 1;
                gEnableBootSND = 1;
                gEnableBGM = 1;
                themeID = 0;
            }""")
replace('src/opl.c','        configSetInt(configOPL, "gp_coverart_fixed", 1);','        configSetInt(configOPL, "gp_coverart_fixed", 1);\n        configSetInt(configOPL, "gp_sopl_defaults_v1", 1);')
# Splash covers the PS2 logical viewport; never change cover.png to the logo.
replace('src/gui.c','rmDrawPixmap(logo, screenWidth >> 1, gTheme->usedHeight >> 1, ALIGN_CENTER, logo->Width, logo->Height, SCALING_RATIO, mycolor);','rmDrawPixmap(logo, 0, 0, ALIGN_NONE, screenWidth, gTheme->usedHeight, 0, mycolor);')
# Each PNG gets a private local replacement slot. No customer artwork in the CI repo.
# Padding follows IEND and is ignored by PNG decoding. It stays inside compiled arrays.
for name,n in [('logo',240000),('background',110000),('info',110000)]:
    p=root/'gfx'/f'{name}.png'
    b=p.read_bytes()
    assert len(b)<n
    marker=(f'GP_SOPL_ART_{name.upper()}_SLOT_V1').encode()
    p.write_bytes(b+marker+bytes(n-len(b)-len(marker)))
# Default internal theme mirrors original Ten-Year layout, reserving bottom safe area.
shutil.copy(here/'conf_theme_OPL.cfg',root/'misc/conf_theme_OPL.cfg')
print('Games Planet sOPL source overlay ready')
