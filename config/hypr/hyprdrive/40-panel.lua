-- hyprdrive fragment 40-panel -- Omarchy settings panel.
-- MACHINE-OWNED above the raw-snippet marker.
if hyprdrive_loaded() then

    -- hyprdrive:binds owned -- the Keybinds section's binds. 30-keybinds.lua's Super+scroll
    -- default steps aside while this line is here.

    -- Super+scroll: one desktop per notch, by number, empty ones included.
    do
        local ok0, a0 = pcall(function() return hl.plugin.hyprdrive.desktop('next') end)
        local ok1, a1 = pcall(function() return hl.plugin.hyprdrive.desktop('prev') end)
        if ok0 and ok1 then
            hl.unbind('SUPER + mouse_down')
            hl.unbind('SUPER + mouse_up')
            hl.bind('SUPER + mouse_down', a0, { description = 'Next desktop (empty ones too)' })
            hl.bind('SUPER + mouse_up', a1, { description = 'Previous desktop (empty ones too)' })
        end
    end

    -- Show the desktop: its windows slide out of view and back (SUPER + D).
    do
        local ok0, a0 = pcall(function() return hl.plugin.hyprdrive.show_desktop() end)
        if ok0 then
            hl.unbind('SUPER + D')
            hl.bind('SUPER + D', a0, { description = 'Show desktop' })
        end
    end
end

-- BEGIN raw-snippet (hand edits below survive regeneration)
-- END raw-snippet
