-- SantaV2077 v1.1.0 - Panel CET de Control + Arsenal Navideño + Estudio de Videollamada (Ricky Goya)

local SantaPanel = {
    overlayOpen = false,
    showPanel = true,
    status = "Listo. Usa las pruebas de mision o el Estudio de Videollamada (secc. 4).",
    captureFile = "captured_coords.txt",
}

local SPOTS = {
    { key = "spot1", label = "TP Spot 1 - Acto I (frente a Ricky Goya)", x = -1415.11, y = -761.82, z = 11.79, yaw = 195.3 },
    { key = "spot2", label = "TP Spot 2 - Acto II (frente a Nicolas Noel)", x = -1532.08, y = -861.84, z = 7.68, yaw = 285.9 },
    { key = "spot4_atm", label = "TP Spot 4 - Acto II-A (Cajero Filantropo)", x = -1219.20, y = -823.20, z = 9.88, yaw = 315.0 },
    { key = "spot6_conf", label = "TP Spot 6 - Acto II-B (Quiosco Confesiones)", x = -1308.50, y = -825.20, z = 11.87, yaw = 315.0 },
    { key = "spot7_carol", label = "TP Spot 7 - Acto II-C (Repetidor Villancicos)", x = -1562.80, y = -914.70, z = 8.56, yaw = 315.0 },
    { key = "spot5_repo", label = "TP Spot 5B - Acto II-D (Paquete Embargado)", x = -1669.80, y = -878.50, z = 8.58, yaw = 315.0 },
    { key = "spot3", label = "TP Spot 3 - Actos III-IV (Patio Rele / Barbara)", x = -1629.88, y = -813.60, z = 7.74, yaw = 220.5 },
    { key = "studio_dark", label = "TP Estudio Oscuro (Patio despejado de noche)", x = -1629.88, y = -813.60, z = 7.74, yaw = 220.5 },
}

local function getSystem(name)
    if not Game or not Game.GetScriptableSystemsContainer then return nil end
    local ok, sys = pcall(function() return Game.GetScriptableSystemsContainer():Get(name) end)
    return ok and sys or nil
end

local function getPlayerPosAndYaw()
    if not Game or not Game.GetPlayer then return nil end
    local p = Game.GetPlayer()
    if not p then return nil end
    return p:GetWorldPosition(), p:GetWorldYaw()
end

local function tpTo(spot)
    local ok, err = pcall(function()
        local p = Game.GetPlayer()
        if not p then error("Carga una partida activa primero.") end
        Game.GetTeleportationFacility():Teleport(p, Vector4.new(spot.x, spot.y, spot.z + 0.15, 1.0), EulerAngles.new(0.0, 0.0, spot.yaw or 0.0))
    end)
    SantaPanel.status = ok and string.format("TP -> %s (%.2f, %.2f, %.2f)", spot.key:upper(), spot.x, spot.y, spot.z) or ("Error TP: " .. tostring(err))
end

local function callSys(sysName, label, fn)
    local sys = getSystem(sysName)
    if not sys then
        SantaPanel.status = "Error: " .. sysName .. " no cargado (revisar redscript log)."
        return
    end
    local ok, err = pcall(function() fn(sys) end)
    SantaPanel.status = ok and label or ("Error: " .. tostring(err))
end

local function captureCoords(tag)
    local pos, yaw = getPlayerPosAndYaw()
    if not pos then SantaPanel.status = "No se pudo leer la posicion."; return end
    local f = io.open(SantaPanel.captureFile, "a")
    if not f then SantaPanel.status = "Error al escribir " .. SantaPanel.captureFile; return end
    f:write(string.format("%s | %s | X=%.2f, Y=%.2f, Z=%.2f, Yaw=%.1f\n", os.date("%Y-%m-%d %H:%M:%S"), tag, pos.x, pos.y, pos.z, yaw or 0.0))
    f:close()
    SantaPanel.status = string.format("Capturado [%s]: (%.2f, %.2f, %.2f | Yaw=%.1f)", tag, pos.x, pos.y, pos.z, yaw or 0.0)
end

registerForEvent("onOverlayOpen", function() SantaPanel.overlayOpen = true end)
registerForEvent("onOverlayClose", function() SantaPanel.overlayOpen = false end)
registerHotkey("santa_v2077_panel", "Mostrar/Ocultar panel S.A.N.T.A. v2.077", function()
    SantaPanel.showPanel = not SantaPanel.showPanel
end)

registerForEvent("onDraw", function()
    if not SantaPanel.overlayOpen or not SantaPanel.showPanel then return end
    ImGui.SetNextWindowSize(500, 560, ImGuiCond.FirstUseEver)
    if ImGui.Begin("S.A.N.T.A. v2.077 - Control y Estudio (The Glen)", true) then
        local pos, yaw = getPlayerPosAndYaw()
        if pos then
            ImGui.Text(string.format("V actual: X=%.2f  Y=%.2f  Z=%.2f  Yaw=%.1f", pos.x, pos.y, pos.z, yaw or 0.0))
        else
            ImGui.Text("V actual: (carga una partida)")
        end
        local sys = getSystem("SantaV2077.SantaSystem")
        if sys then
            local ok, st = pcall(function() return sys:GetCurrentStage() end)
            if ok then ImGui.Text(string.format("Fase actual (santa_v2077_stage): %d", st)) end
        end

        ImGui.Separator()
        ImGui.Text("1) Saltos de mision y pruebas rapidas:")
        if ImGui.Button("Iniciar Mision (Acto I - Ricky)") then
            callSys("SantaV2077.SantaSystem", "Mision iniciada (Acto I - Ricky Goya).", function(s) s:StartQuestFromCET() end)
            tpTo(SPOTS[1])
        end
        ImGui.SameLine()
        if ImGui.Button("Videollamada de Apertura (Ricky)") then
            callSys("SantaV2077.SantaSystem", "Llamada entrante de Ricky Goya (pulsa contestar).", function(s) s:StartRickyOpeningVideocall(true) end)
        end
        if ImGui.Button("Saltar a Acto II (Nicolas Noel)") then
            callSys("SantaV2077.SantaSystem", "Salto a Acto II (Nicolas Noel).", function(s) s:JumpToStageFromCET(30) end)
            tpTo(SPOTS[2])
        end
        ImGui.SameLine()
        if ImGui.Button("Saltar a Pistas (Acto I-B)") then
            callSys("SantaV2077.SantaSystem", "Salto a Pista 1/3 (Maquina burritos).", function(s) s:JumpToStageFromCET(21) end)
            tpTo(SPOTS[1])
        end
        if ImGui.Button("Acto II-A (Cajero)") then
            callSys("SantaV2077.SantaSystem", "Salto a Acto II-A (Cajero Filantropo).", function(s) s:JumpToStageFromCET(32) end)
            tpTo(SPOTS[3])
        end
        ImGui.SameLine()
        if ImGui.Button("II-B (Confesiones)") then
            callSys("SantaV2077.SantaSystem", "Salto a Acto II-B (Quiosco Confesiones).", function(s) s:JumpToStageFromCET(33) end)
            tpTo(SPOTS[4])
        end
        ImGui.SameLine()
        if ImGui.Button("II-C (Villancicos)") then
            callSys("SantaV2077.SantaSystem", "Salto a Acto II-C (Repetidor Villancicos).", function(s) s:JumpToStageFromCET(34) end)
            tpTo(SPOTS[5])
        end
        if ImGui.Button("Acto II-D (Lista Buena Spot 5B)") then
            callSys("SantaV2077.SantaSystem", "Salto a Acto II-D (Paquete Embargado).", function(s) s:JumpToStageFromCET(35) end)
            tpTo(SPOTS[6])
        end
        ImGui.SameLine()
        if ImGui.Button("Acto III (Rele / Barbara)") then
            callSys("SantaV2077.SantaSystem", "Salto a Acto III (Patio del Rele).", function(s) s:JumpToStageFromCET(40) end)
            tpTo(SPOTS[7])
        end
        if ImGui.Button("Cara a Cara Barbara") then
            callSys("SantaV2077.SantaSystem", "Salto a Acto III-B (Barbara Cat).", function(s) s:JumpToStageFromCET(45) end)
            tpTo(SPOTS[7])
        end
        ImGui.SameLine()
        if ImGui.Button("Consola Final") then
            callSys("SantaV2077.SantaSystem", "Salto a Consola Final (Acto IV).", function(s) s:JumpToStageFromCET(50) end)
            tpTo(SPOTS[7])
        end
        ImGui.SameLine()
        if ImGui.Button("Reiniciar Mision") then
            callSys("SantaV2077.SantaSystem", "Mision reiniciada.", function(s) s:ResetQuestFromCET() end)
        end
        if ImGui.Button("Ver Ficha Recompensas (Final B)") then
            callSys("SantaV2077.SantaSystem", "Ficha visual de recompensas (Final B).", function(s) s:ShowRewardCard(2) end)
        end
        ImGui.SameLine()
        if ImGui.Button("Reclamar Arsenal Navideno v1.1.0 (3 armas)") then
            callSys("SantaV2077.SantaSystem", "Entregando arsenal navideno v1.1.0...", function(s) s:GrantHolidayArsenalv110() end)
        end
        ImGui.SameLine()
        if ImGui.Button("Silenciar/Activar Villancicos") then
            callSys("SantaV2077.SantaSystem", "Estado de villancicos alternado.", function(s)
                local on = s:ToggleCarolMusicFromCET()
                SantaPanel.status = on and "Villancicos activados." or "Villancicos silenciados desde CET."
            end)
        end
        ImGui.SameLine()
        if ImGui.Button("Siguiente Villancico") then
            callSys("SantaV2077.SantaSystem", "Cambiando al siguiente villancico...", function(s) s:NextCarolTrackFromCET() end)
        end

        ImGui.Separator()
        ImGui.Text("2) Teletransporte libre:")
        for i = 1, 7 do
            if ImGui.Button(SPOTS[i].label) then tpTo(SPOTS[i]) end
        end

        ImGui.Separator()
        ImGui.Text("3) Capturar posicion actual:")
        if ImGui.Button("Capturar Punto Aqui (captured_coords.txt)") then captureCoords("Ajuste_En_Vivo") end

        ImGui.Separator()
        ImGui.Text("4) Estudio de Videollamada (Grabar a Ricky en Bandicam):")
        local studio = getSystem("SantaV2077.SantaHolocallStudioSystem")
        if studio then
            local ok, msg = pcall(function() return studio:GetStudioStatusText() end)
            if ok then ImGui.TextWrapped("Estado: " .. tostring(msg)) end
        end
        if ImGui.Button("TP Fondo Oscuro + Noche 22:00") then
            callSys("SantaV2077.SantaHolocallStudioSystem", "Hora fijada 22:00 y TP a fondo despejado.", function(st) st:SetNightTime2200() end)
            tpTo(SPOTS[8])
        end
        if ImGui.Button("[1] Colocar a Ricky frente a ti (1.35 m)") then
            callSys("SantaV2077.SantaHolocallStudioSystem", "Ricky colocado a 1.35 m con luces de retrato.", function(st) st:StartRickyStudio() end)
        end
        if ImGui.Button("[2] Toma Completa: Hablando + Callado (tras 3 s)") then
            callSys("SantaV2077.SantaHolocallStudioSystem", "Cierra el overlay CET YA: arranca en 3 s (~14 s hablando + >10 s callado).", function(st) st:PlayStudioFullTake(3.0) end)
        end
        if ImGui.Button("Solo Hablando") then
            callSys("SantaV2077.SantaHolocallStudioSystem", "Ricky hablando (JALI + gestos).", function(st) st:PlayStudioTalkOnly() end)
        end
        ImGui.SameLine()
        if ImGui.Button("Solo Callado") then
            callSys("SantaV2077.SantaHolocallStudioSystem", "Ricky callado (Idle).", function(st) st:PlayStudioIdleOnly() end)
        end
        ImGui.SameLine()
        if ImGui.Button("Cerrar Estudio") then
            callSys("SantaV2077.SantaHolocallStudioSystem", "Estudio cerrado.", function(st) st:StopRickyStudio() end)
        end

        ImGui.Separator()
        ImGui.TextWrapped(SantaPanel.status)
    end
    ImGui.End()
end)
