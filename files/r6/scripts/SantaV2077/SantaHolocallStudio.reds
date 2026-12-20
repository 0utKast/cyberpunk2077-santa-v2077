// S.A.N.T.A. v2.077 — Estudio de Grabación de Videollamada (Ricky «Chollos» Goya)
// Escena limpia a 1.35 m frente a V con iluminación de retrato, retícula oculta,
// voz real Audioware + JALI 30 FPS hablando (clips 1 + 2 = ~13.7 s) con gestos calmados
// y transición automática a postura callada/escuchando (>10 s) para grabar en Bandicam.

module SantaV2077

public class SantaStudioTickCallback extends DelayCallback {
    public let system: wref<SantaHolocallStudioSystem>;
    public let token: Int32;

    public func Call() -> Void {
        if IsDefined(this.system) {
            this.system.OnStudioTick(this.token);
        }
    }
}

public class SantaStudioSequenceCallback extends DelayCallback {
    public let system: wref<SantaHolocallStudioSystem>;
    public let token: Int32;
    public let phase: Int32;

    public func Call() -> Void {
        if IsDefined(this.system) {
            this.system.ExecuteStudioSequencePhase(this.token, this.phase);
        }
    }
}

public class SantaStudioGestureCallback extends DelayCallback {
    public let system: wref<SantaHolocallStudioSystem>;
    public let token: Int32;
    public let entryId: Int32;

    public func Call() -> Void {
        if IsDefined(this.system) {
            this.system.ExecuteStudioGesture(this.token, this.entryId);
        }
    }
}

public class SantaHolocallStudioSystem extends ScriptableSystem {
    private let m_studioActive: Bool;
    private let m_studioToken: Int32;
    private let m_takeToken: Int32;
    private let m_studioState: Int32; // 0=Inactivo, 1=Listo, 2=Hablando, 3=Callado
    private let m_rickyId: EntityID;
    private let m_anchorId: EntityID;
    private let m_lightsId: EntityID;
    private let m_wsAttempts: Int32;
    private let m_wsLastTryAt: Float;
    private let m_lookAtEvt: ref<LookAtAddEvent>;
    private let m_crosshairCtrl: wref<gameuiCrosshairContainerController>;
    private let m_persistentDotCtrl: wref<CrosshairGameControllerPersistentDot>;

    public static func GetInstance(game: GameInstance) -> ref<SantaHolocallStudioSystem> {
        return GameInstance.GetScriptableSystemsContainer(game).Get(n"SantaV2077.SantaHolocallStudioSystem") as SantaHolocallStudioSystem;
    }

    private func OnAttach() -> Void {
        this.m_studioActive = false;
        this.m_studioToken = 0;
        this.m_takeToken = 0;
        this.m_studioState = 0;
    }

    private func OnDetach() -> Void {
        this.m_studioActive = false;
        this.m_studioToken += 1;
        this.m_takeToken += 1;
    }

    public final func IsStudioActive() -> Bool = this.m_studioActive;

    public final func IsStudioLipSyncEntity(eid: EntityID) -> Bool {
        return this.m_studioActive && this.m_studioState == 2 && EntityID.IsDefined(this.m_rickyId) && Equals(this.m_rickyId, eid);
    }

    public final func GetStudioStatusText() -> String {
        if !this.m_studioActive {
            return "Inactivo (pulsa [1] para colocar a Ricky Goya frente a ti)";
        }
        if this.m_studioState == 2 {
            return "HABLANDO (Audio real + JALI 30 FPS + Gestos calmados)";
        }
        if this.m_studioState == 3 {
            return "CALLADO / ESCUCHANDO (Boca cerrada, ideal para ventana idle)";
        }
        return "Listo (Idle) - pulsa [2], cierra CET enseguida y graba en Bandicam.";
    }

    public final func RegisterCrosshairController(ctrl: wref<gameuiCrosshairContainerController>) -> Void {
        this.m_crosshairCtrl = ctrl;
    }

    public final func RegisterPersistentDotController(ctrl: wref<CrosshairGameControllerPersistentDot>) -> Void {
        this.m_persistentDotCtrl = ctrl;
    }

    private final func SetStudioCrosshairHidden(hidden: Bool) -> Void {
        if IsDefined(this.m_crosshairCtrl) {
            let rootW: wref<inkWidget> = this.m_crosshairCtrl.GetRootWidget();
            if IsDefined(rootW) {
                rootW.SetVisible(!hidden);
            }
        }
        if IsDefined(this.m_persistentDotCtrl) {
            let dotRoot: wref<inkWidget> = this.m_persistentDotCtrl.GetRootWidget();
            if IsDefined(dotRoot) {
                dotRoot.SetVisible(!hidden);
            }
        }
    }

    public final func EnsureStudioUnblurredAndLive() -> Void {
        let game: GameInstance = this.GetGameInstance();
        let uiSysBB: ref<IBlackboard> = GameInstance.GetBlackboardSystem(game).Get(GetAllBlackboardDefs().UI_System);
        if IsDefined(uiSysBB) {
            uiSysBB.SetBool(GetAllBlackboardDefs().UI_System.CircularBlurEnabled, false);
            uiSysBB.SetFloat(GetAllBlackboardDefs().UI_System.CircularBlurBlendTime, 0.05);
        }
        let sysHandler: wref<inkISystemRequestsHandler> = GameInstance.GetSystemRequestsHandler();
        if IsDefined(sysHandler) && sysHandler.IsGamePaused() {
            sysHandler.UnpauseGame();
        }
    }

    public final func SetNightTime2200() -> Void {
        GameInstance.GetTimeSystem(this.GetGameInstance()).SetGameTimeByHMS(22, 0, 0, n"SantaV2077");
    }

    private final func NormalizeYaw180(yaw: Float) -> Float {
        let a: Float = yaw;
        while a > 180.00 { a -= 360.00; }
        while a < -180.00 { a += 360.00; }
        return a;
    }

    private final func ResolveStudioFloorZ(candPos: Vector4, playerZ: Float) -> Float {
        let sqs: ref<SpatialQueriesSystem> = GameInstance.GetSpatialQueriesSystem(this.GetGameInstance());
        if !IsDefined(sqs) {
            return playerZ;
        }
        let startPos: Vector4 = new Vector4(candPos.X, candPos.Y, playerZ + 0.55, 1.00);
        let endPos: Vector4 = new Vector4(candPos.X, candPos.Y, playerZ - 2.20, 1.00);
        let hitResult: TraceResult;
        if sqs.SyncRaycastByCollisionGroup(startPos, endPos, n"Static", hitResult, true, false) && TraceResult.IsValid(hitResult) {
            let hz: Float = hitResult.position.Z;
            if hz <= (playerZ + 0.55) && hz >= (playerZ - 2.20) {
                return hz;
            }
        }
        return playerZ;
    }

    private final func DespawnStudioEntities() -> Void {
        let game: GameInstance = this.GetGameInstance();
        let des: ref<DynamicEntitySystem> = GameInstance.GetDynamicEntitySystem();
        if IsDefined(des) {
            if EntityID.IsDefined(this.m_rickyId) && des.IsSpawned(this.m_rickyId) {
                let npc: ref<NPCPuppet> = des.GetEntity(this.m_rickyId) as NPCPuppet;
                let ws: ref<WorkspotGameSystem> = GameInstance.GetWorkspotSystem(game);
                if IsDefined(npc) && IsDefined(ws) && ws.IsActorInWorkspot(npc) {
                    ws.SendFastExitSignal(npc, new Vector3(0.00, 0.00, 0.00), false, false, true, false);
                    ws.StopNpcInWorkspot(npc);
                }
            }
            des.DeleteTagged(n"SantaV2077_StudioRicky");
            des.DeleteTagged(n"SantaV2077_StudioWS");
        }
        let ses: ref<StaticEntitySystem> = GameInstance.GetStaticEntitySystem();
        if IsDefined(ses) && EntityID.IsDefined(this.m_lightsId) && ses.IsSpawned(this.m_lightsId) {
            ses.DespawnEntity(this.m_lightsId);
        }
        this.m_rickyId = new EntityID();
        this.m_anchorId = new EntityID();
        this.m_lightsId = new EntityID();
        this.m_lookAtEvt = null;
    }

    public final func StartRickyStudio() -> Void {
        let game: GameInstance = this.GetGameInstance();
        let player: ref<PlayerPuppet> = GameInstance.GetPlayerSystem(game).GetLocalPlayerMainGameObject() as PlayerPuppet;
        if !IsDefined(player) {
            return;
        }
        this.DespawnStudioEntities();
        this.m_studioToken += 1;
        this.m_takeToken += 1;
        this.m_wsAttempts = 0;
        this.m_wsLastTryAt = 0.00;

        let pPos: Vector4 = player.GetWorldPosition();
        let fwd: Vector4 = player.GetWorldForward();
        let lenSq: Float = fwd.X * fwd.X + fwd.Y * fwd.Y;
        if lenSq > 0.0001 {
            let inv: Float = 1.00 / SqrtF(lenSq);
            fwd.X *= inv;
            fwd.Y *= inv;
        } else {
            fwd.X = 0.00;
            fwd.Y = 1.00;
        }

        let rickyPos: Vector4 = new Vector4(pPos.X + fwd.X * 1.35, pPos.Y + fwd.Y * 1.35, pPos.Z, 1.00);
        rickyPos.Z = this.ResolveStudioFloorZ(rickyPos, pPos.Z);
        let rickyYaw: Float = this.NormalizeYaw180(player.GetWorldYaw() + 180.00);

        let des: ref<DynamicEntitySystem> = GameInstance.GetDynamicEntitySystem();
        if IsDefined(des) && des.IsReady() {
            let npcSpec: ref<DynamicEntitySpec> = new DynamicEntitySpec();
            npcSpec.recordID = t"Character.SantaV2077_RickyGoya";
            npcSpec.appearanceName = n"default";
            npcSpec.position = rickyPos;
            let npcAng: EulerAngles;
            npcAng.Yaw = rickyYaw;
            npcSpec.orientation = EulerAngles.ToQuat(npcAng);
            npcSpec.persistState = false;
            npcSpec.persistSpawn = false;
            npcSpec.alwaysSpawned = true;
            npcSpec.spawnInView = true;
            npcSpec.active = true;
            npcSpec.tags = [n"SantaV2077_NPC", n"SantaV2077_StudioRicky"];
            this.m_rickyId = des.CreateEntity(npcSpec);

            let wsSpec: ref<DynamicEntitySpec> = new DynamicEntitySpec();
            wsSpec.templatePath = r"santa_v2077\\entities\\santa_ws_ricky.ent";
            wsSpec.position = rickyPos;
            wsSpec.orientation = EulerAngles.ToQuat(npcAng);
            wsSpec.persistState = false;
            wsSpec.persistSpawn = false;
            wsSpec.alwaysSpawned = true;
            wsSpec.spawnInView = true;
            wsSpec.active = true;
            wsSpec.tags = [n"SantaV2077_WS", n"SantaV2077_StudioWS"];
            this.m_anchorId = des.CreateEntity(wsSpec);
        }

        let ses: ref<StaticEntitySystem> = GameInstance.GetStaticEntitySystem();
        if IsDefined(ses) && ses.IsReady() {
            let lightSpec: ref<StaticEntitySpec> = new StaticEntitySpec();
            lightSpec.templatePath = r"santa_v2077\\entities\\santa_holo_record_lights.ent";
            lightSpec.position = rickyPos;
            let lightAng: EulerAngles;
            lightAng.Yaw = rickyYaw;
            lightSpec.orientation = EulerAngles.ToQuat(lightAng);
            lightSpec.attached = true;
            lightSpec.tags = [n"SantaV2077_Prop", n"SantaV2077_StudioLights"];
            this.m_lightsId = ses.SpawnEntity(lightSpec);
        }

        this.m_studioActive = true;
        this.m_studioState = 1;
        this.EnsureStudioUnblurredAndLive();
        this.SetStudioCrosshairHidden(true);
        this.ScheduleStudioTick(this.m_studioToken, 0.25);
    }

    public final func StopRickyStudio() -> Void {
        let game: GameInstance = this.GetGameInstance();
        SantaAudioBridge.StopSpeech(game, n"santa_studio_ricky_01", this.m_rickyId, n"Ricky Goya");
        SantaAudioBridge.StopSpeech(game, n"santa_studio_ricky_02", this.m_rickyId, n"Ricky Goya");
        this.m_studioActive = false;
        this.m_studioState = 0;
        this.m_studioToken += 1;
        this.m_takeToken += 1;
        this.ApplyRickyLipSync(0, 1, 1, 0.00);
        this.DespawnStudioEntities();
        this.SetStudioCrosshairHidden(false);
    }

    public final func PlayStudioFullTake(delaySec: Float) -> Void {
        if !this.m_studioActive {
            this.StartRickyStudio();
        }
        this.m_takeToken += 1;
        let cb: ref<SantaStudioSequenceCallback> = new SantaStudioSequenceCallback();
        cb.system = this;
        cb.token = this.m_takeToken;
        cb.phase = 1;
        GameInstance.GetDelaySystem(this.GetGameInstance()).DelayCallback(cb, MaxF(0.10, delaySec), false);
    }

    public final func PlayStudioTalkOnly() -> Void {
        let justStarted: Bool = false;
        if !this.m_studioActive {
            this.StartRickyStudio();
            justStarted = true;
        }
        this.m_takeToken += 1;
        if justStarted {
            let cb: ref<SantaStudioSequenceCallback> = new SantaStudioSequenceCallback();
            cb.system = this;
            cb.token = this.m_takeToken;
            cb.phase = 3;
            GameInstance.GetDelaySystem(this.GetGameInstance()).DelayCallback(cb, 0.45, false);
        } else {
            this.BeginRickySpeaking(this.m_takeToken, false);
        }
    }

    public final func PlayStudioIdleOnly() -> Void {
        if !this.m_studioActive {
            return;
        }
        this.m_takeToken += 1;
        this.BeginRickySilentIdle();
    }

    public final func ExecuteStudioSequencePhase(token: Int32, phase: Int32) -> Void {
        if !this.m_studioActive || token != this.m_takeToken {
            return;
        }
        if phase == 1 {
            this.BeginRickySpeaking(token, true);
        } else if phase == 2 {
            this.BeginRickySilentIdle();
        } else if phase == 3 {
            this.BeginRickySpeaking(token, false);
        } else if phase == 4 {
            this.SwitchToSecondStudioClip();
        }
    }

    public final func ExecuteStudioGesture(token: Int32, entryId: Int32) -> Void {
        if !this.m_studioActive || token != this.m_takeToken || entryId <= 0 {
            return;
        }
        let game: GameInstance = this.GetGameInstance();
        let des: ref<DynamicEntitySystem> = GameInstance.GetDynamicEntitySystem();
        if !IsDefined(des) || !EntityID.IsDefined(this.m_rickyId) || !des.IsSpawned(this.m_rickyId) {
            return;
        }
        let npc: ref<NPCPuppet> = des.GetEntity(this.m_rickyId) as NPCPuppet;
        let ws: ref<WorkspotGameSystem> = GameInstance.GetWorkspotSystem(game);
        if IsDefined(npc) && !npc.IsDead() && IsDefined(ws) && ws.IsActorInWorkspot(npc) {
            ws.SendJumpCommandEnt(npc, entryId, false);
        }
    }

    private final func BeginRickySpeaking(token: Int32, scheduleIdleAfter: Bool) -> Void {
        let game: GameInstance = this.GetGameInstance();
        this.EnsureStudioUnblurredAndLive();
        this.SetStudioCrosshairHidden(true);
        let player: ref<PlayerPuppet> = GameInstance.GetPlayerSystem(game).GetLocalPlayerMainGameObject() as PlayerPuppet;
        if IsDefined(player) {
            this.EnsureRickyInWorkspot(player);
        }

        SantaAudioBridge.SyncBackendState(game, false);
        this.m_studioState = 2;
        this.ApplyRickyLipSync(1, 1, 1, 1.00); // santa_studio_ricky_01 (6.88 s ES / 6.56 s EN)
        let d1: Float = SantaAudioBridge.ResolveSpeechDuration(game, n"santa_studio_ricky_01", 6.88);
        SantaAudioBridge.PlaySpeech(game, n"santa_studio_ricky_01", this.m_rickyId, n"Ricky Goya");

        this.ScheduleGesture(token, 21, 0.50); // talk__neutral__01
        this.ScheduleGesture(token, 25, 2.80); // 2h_flick__01
        this.ScheduleGesture(token, 28, 5.10); // describe_left__01

        let ds: ref<DelaySystem> = GameInstance.GetDelaySystem(game);
        let clip2Delay: Float = MaxF(1.00, d1 + 0.12);
        let clip2Cb: ref<SantaStudioSequenceCallback> = new SantaStudioSequenceCallback();
        clip2Cb.system = this;
        clip2Cb.token = token;
        clip2Cb.phase = 4;
        ds.DelayCallback(clip2Cb, clip2Delay, false);

        this.ScheduleGesture(token, 24, clip2Delay + 0.60); // talk__neutral__07
        this.ScheduleGesture(token, 31, clip2Delay + 3.00); // this_or_that__01
        this.ScheduleGesture(token, 32, clip2Delay + 5.10); // yes__head__01

        if scheduleIdleAfter {
            let d2: Float = SantaAudioBridge.ResolveSpeechDuration(game, n"santa_studio_ricky_02", 6.72);
            let idleCb: ref<SantaStudioSequenceCallback> = new SantaStudioSequenceCallback();
            idleCb.system = this;
            idleCb.token = token;
            idleCb.phase = 2;
            ds.DelayCallback(idleCb, clip2Delay + MaxF(1.00, d2 + 0.25), false);
        }
    }

    private final func SwitchToSecondStudioClip() -> Void {
        if !this.m_studioActive {
            return;
        }
        let game: GameInstance = this.GetGameInstance();
        this.m_studioState = 2;
        this.ApplyRickyLipSync(2, 1, 2, 1.00); // santa_studio_ricky_02
        SantaAudioBridge.PlaySpeech(game, n"santa_studio_ricky_02", this.m_rickyId, n"Ricky Goya");
    }

    private final func BeginRickySilentIdle() -> Void {
        this.m_studioState = 3;
        this.ApplyRickyLipSync(0, 1, 1, 0.00);
        let game: GameInstance = this.GetGameInstance();
        let des: ref<DynamicEntitySystem> = GameInstance.GetDynamicEntitySystem();
        if IsDefined(des) && EntityID.IsDefined(this.m_rickyId) && des.IsSpawned(this.m_rickyId) {
            let npc: ref<NPCPuppet> = des.GetEntity(this.m_rickyId) as NPCPuppet;
            let ws: ref<WorkspotGameSystem> = GameInstance.GetWorkspotSystem(game);
            if IsDefined(npc) && !npc.IsDead() && IsDefined(ws) && ws.IsActorInWorkspot(npc) {
                ws.SendJumpCommandEnt(npc, 4, false);
            }
        }
    }

    private final func ScheduleGesture(token: Int32, entryId: Int32, delaySec: Float) -> Void {
        let cb: ref<SantaStudioGestureCallback> = new SantaStudioGestureCallback();
        cb.system = this;
        cb.token = token;
        cb.entryId = entryId;
        GameInstance.GetDelaySystem(this.GetGameInstance()).DelayCallback(cb, delaySec, false);
    }

    private final func ApplyRickyLipSync(slot: Int32, bank: Int32, clip: Int32, weight: Float) -> Void {
        let des: ref<DynamicEntitySystem> = GameInstance.GetDynamicEntitySystem();
        if !IsDefined(des) || !EntityID.IsDefined(this.m_rickyId) || !des.IsSpawned(this.m_rickyId) {
            return;
        }
        let npc: ref<NPCPuppet> = des.GetEntity(this.m_rickyId) as NPCPuppet;
        if !IsDefined(npc) || npc.IsDead() {
            return;
        }
        let feat: ref<AnimFeature_SantaLipSync> = new AnimFeature_SantaLipSync();
        feat.slot = slot;
        feat.bank = bank;
        feat.clip = clip;
        feat.weight = weight;
        AnimationControllerComponent.ApplyFeatureToReplicate(npc, n"SantaLipSync", feat);
    }

    private final func ScheduleStudioTick(token: Int32, delaySec: Float) -> Void {
        let cb: ref<SantaStudioTickCallback> = new SantaStudioTickCallback();
        cb.system = this;
        cb.token = token;
        GameInstance.GetDelaySystem(this.GetGameInstance()).DelayCallback(cb, delaySec, false);
    }

    public final func OnStudioTick(token: Int32) -> Void {
        if !this.m_studioActive || token != this.m_studioToken {
            return;
        }
        this.EnsureStudioUnblurredAndLive();
        this.SetStudioCrosshairHidden(true);
        let player: ref<PlayerPuppet> = GameInstance.GetPlayerSystem(this.GetGameInstance()).GetLocalPlayerMainGameObject() as PlayerPuppet;
        if IsDefined(player) {
            this.EnsureRickyInWorkspot(player);
        }
        this.ScheduleStudioTick(token, 0.25);
    }

    private final func EnsureRickyInWorkspot(player: ref<PlayerPuppet>) -> Void {
        if !EntityID.IsDefined(this.m_rickyId) || !EntityID.IsDefined(this.m_anchorId) {
            return;
        }
        let game: GameInstance = this.GetGameInstance();
        let des: ref<DynamicEntitySystem> = GameInstance.GetDynamicEntitySystem();
        if !IsDefined(des) || !des.IsSpawned(this.m_rickyId) || !des.IsSpawned(this.m_anchorId) {
            return;
        }
        let npc: ref<NPCPuppet> = des.GetEntity(this.m_rickyId) as NPCPuppet;
        let anchor: ref<GameObject> = des.GetEntity(this.m_anchorId) as GameObject;
        let ws: ref<WorkspotGameSystem> = GameInstance.GetWorkspotSystem(game);
        if !IsDefined(npc) || npc.IsDead() || !IsDefined(anchor) || !IsDefined(ws) {
            return;
        }

        let gms: ref<GodModeSystem> = GameInstance.GetGodModeSystem(game);
        if IsDefined(gms) {
            gms.AddGodMode(this.m_rickyId, gameGodModeType.Immortal, n"SantaV2077");
        }
        npc.SantaDisableVanillaInteraction();

        if ws.IsActorInWorkspot(npc) {
            if IsDefined(player) && !IsDefined(this.m_lookAtEvt) {
                this.ApplyRickyLookAt(npc, player);
            }
            return;
        }

        NPCPuppet.ChangeHighLevelState(npc, gamedataNPCHighLevelState.Relaxed);
        NPCPuppet.ChangeStanceState(npc, gamedataNPCStanceState.Stand);

        let nowSim: Float = EngineTime.ToFloat(GameInstance.GetSimTime(game));
        let interval: Float = this.m_wsAttempts <= 5 ? 0.45 : 2.50;
        if (nowSim - this.m_wsLastTryAt) < interval {
            return;
        }
        let tier: Int32 = (this.m_wsAttempts % 3) + 1;
        if tier == 1 {
            ws.PlayInDeviceSimple(anchor, npc, false, n"workspot", n"None", n"None", 0.00, WorkspotSlidingBehaviour.PlayAtResourcePosition);
        } else if tier == 2 {
            ws.PlayInDevice(anchor, npc, n"lockedCamera", n"workspot", n"None", n"None", 0.00, WorkspotSlidingBehaviour.PlayAtResourcePosition);
        } else {
            ws.PlayNpcInWorkspot(npc, anchor, anchor, n"workspot", n"None", 0.00);
        }
        this.m_wsAttempts += 1;
        this.m_wsLastTryAt = nowSim;
    }

    private final func ApplyRickyLookAt(npc: ref<NPCPuppet>, player: ref<PlayerPuppet>) -> Void {
        if !IsDefined(npc) || !IsDefined(player) || npc.IsDead() {
            return;
        }
        if IsDefined(this.m_lookAtEvt) {
            LookAtRemoveEvent.QueueRemoveLookatEvent(npc, this.m_lookAtEvt);
            this.m_lookAtEvt = null;
        }
        let lookEvt: ref<LookAtAddEvent> = new LookAtAddEvent();
        lookEvt.SetEntityTarget(player, n"pla_default_tgt", new Vector4(0.00, 0.00, 0.00, 0.00));
        lookEvt.SetStyle(animLookAtStyle.Normal);
        lookEvt.request.limits.softLimitDegrees = 360.00;
        lookEvt.request.limits.hardLimitDegrees = 270.00;
        lookEvt.request.limits.backLimitDegrees = 210.00;
        lookEvt.request.limits.hardLimitDistance = GetLookAtLimitDistanceValue(animLookAtLimitDistanceType.None);
        lookEvt.request.calculatePositionInParentSpace = true;
        lookEvt.bodyPart = n"Eyes";
        let parts: array<LookAtPartRequest>;
        let headReq: LookAtPartRequest;
        headReq.partName = n"Head";
        headReq.weight = 0.85;
        headReq.suppress = 0.72;
        headReq.mode = 0;
        ArrayPush(parts, headReq);
        let chestReq: LookAtPartRequest;
        chestReq.partName = n"Chest";
        chestReq.weight = 0.40;
        chestReq.suppress = 0.65;
        chestReq.mode = 0;
        ArrayPush(parts, chestReq);
        lookEvt.SetAdditionalPartsArray(parts);
        npc.QueueEvent(lookEvt);
        this.m_lookAtEvt = lookEvt;
    }
}

@addMethod(NPCPuppet)
public final func SantaDisableVanillaInteraction() -> Void {
    if IsDefined(this.m_interactionComponent) {
        this.m_interactionComponent.Toggle(false);
    }
    let ic: ref<IComponent> = this.FindComponentByName(n"interactions");
    if IsDefined(ic) {
        ic.Toggle(false);
    }
}

@wrapMethod(GameObject)
public final static func PlayVoiceOver(
    self: ref<GameObject>,
    voName: CName,
    debugInitialContext: CName,
    opt delay: Float,
    opt answeringEntityID: EntityID,
    opt canPlayInVehicle: Bool
) -> DelayID {
    if IsDefined(self) {
        let des: ref<DynamicEntitySystem> = GameInstance.GetDynamicEntitySystem();
        if IsDefined(des) && (des.IsTagged(self.GetEntityID(), n"SantaV2077_NPC") || des.IsTagged(self.GetEntityID(), n"SantaV2077_StudioRicky")) {
            return GetInvalidDelayID();
        }
    }
    return wrappedMethod(self, voName, debugInitialContext, delay, answeringEntityID, canPlayInVehicle);
}

@wrapMethod(gameuiCrosshairContainerController)
protected cb func OnInitialize() -> Bool {
    let ok: Bool = wrappedMethod();
    let player: ref<GameObject> = this.GetPlayerControlledObject();
    if IsDefined(player) {
        let studio: ref<SantaHolocallStudioSystem> = SantaHolocallStudioSystem.GetInstance(player.GetGame());
        if IsDefined(studio) {
            studio.RegisterCrosshairController(this);
            if studio.IsStudioActive() {
                let rootW: wref<inkWidget> = this.GetRootWidget();
                if IsDefined(rootW) { rootW.SetVisible(false); }
            }
        }
    }
    return ok;
}

@wrapMethod(CrosshairGameControllerPersistentDot)
protected cb func OnInitialize() -> Bool {
    let ok: Bool = wrappedMethod();
    let player: ref<GameObject> = this.GetPlayerControlledObject();
    if IsDefined(player) {
        let studio: ref<SantaHolocallStudioSystem> = SantaHolocallStudioSystem.GetInstance(player.GetGame());
        if IsDefined(studio) {
            studio.RegisterPersistentDotController(this);
            if studio.IsStudioActive() {
                let rootW: wref<inkWidget> = this.GetRootWidget();
                if IsDefined(rootW) { rootW.SetVisible(false); }
            }
        }
    }
    return ok;
}
