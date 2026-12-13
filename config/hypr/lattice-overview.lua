-- Fathom checks its enabled state before claiming Alt+Tab.
local path = os.getenv("HOME") .. "/.config/omarchy/plugins/omx.pxldrive/modules/switcher/hypr/fathom.lua"
local file = io.open(path, "r")
if file then
    file:close()
    dofile(path)
end

-- Keep Hyprdrive as the only renderer. Let Omalattice handle its own
-- overview if the native plugin is absent.
if hyprdrive_loaded and hyprdrive_loaded() then
    _G.__lattice_hyprdrive = function()
        hl.dispatch(hl.plugin.hyprdrive.overview("toggle all"))
    end
    -- An upstream build without the apps action keeps its regular overview.
    local supported, apps = pcall(hl.plugin.hyprdrive.overview, "apps all")
    hl.unbind("SUPER + TAB")
    hl.bind("SUPER + TAB", supported and apps or hl.plugin.hyprdrive.overview("toggle all"),
        { description = supported and "Toggle PXLdrive applications" or "Toggle PXLdrive overview" })
end
