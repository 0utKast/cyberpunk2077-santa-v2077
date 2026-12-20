// S.A.N.T.A. v2.077 (SantaV2077) — Sistema completo v0.2.0 (4 actos + 3 finales)
// Incluye: voces de V (fem/male ES+EN), JALI 30 FPS + Workspots multi-gesto (Ricky y Nicolás),
// pistas secuenciales 1 Objetivo = 1 Pin, y compatibilidad con Estudio de Videollamada de Ricky.
// 100 % Juego Base 2.x (0 refs ep1).
module SantaV2077

import Codeware.UI.*

// ---------------------------------------------------------------------------
// Callbacks y estructuras auxiliares
// ---------------------------------------------------------------------------

public class SantaTickCallback extends DelayCallback {
    public let system: wref<SantaSystem>;

    public func Call() -> Void {
        if IsDefined(this.system) {
            this.system.OnSantaTick();
        }
    }
}

public class SantaSpeechStep {
    public let eventName: CName;
    public let speakerTag: CName; // n"v" | n"nicolas" | n"santa" | n"ricky" | n"barbara" | n"vending" | n"pa"
    public let fallbackDuration: Float;
}

public class SantaSpeechSeqCallback extends DelayCallback {
    public let system: wref<SantaSystem>;
    public let token: Int32;
    public let nextIndex: Int32;

    public func Call() -> Void {
        if IsDefined(this.system) {
            this.system.AdvanceSpeechSequence(this.token, this.nextIndex);
        }
    }
}

public class SantaSubHideCallback extends DelayCallback {
    public let system: wref<SantaSystem>;
    public let token: Int32;

    public func Call() -> Void {
        if IsDefined(this.system) {
            this.system.HideSubtitleIfToken(this.token);
        }
    }
}

public class SantaDelayedItemCallback extends DelayCallback {
    public let system: wref<SantaSystem>;
    public let itemTdb: TweakDBID;
    public let amount: Int32;

    public func Call() -> Void {
        if IsDefined(this.system) {
            let game: GameInstance = this.system.GetGameInstance();
            let player: ref<PlayerPuppet> = GameInstance.GetPlayerSystem(game).GetLocalPlayerMainGameObject() as PlayerPuppet;
            if IsDefined(player) {
                let ts: ref<TransactionSystem> = GameInstance.GetTransactionSystem(game);
                if IsDefined(ts) {
                    ts.GiveItemByTDBID(player, this.itemTdb, this.amount);
                }
            }
        }
    }
}

public class SantaHoloFadeCallback extends DelayCallback {
    public let ctrl: wref<HudPhoneAvatarController>;
    public let token: Int32;

    public func Call() -> Void {
        if IsDefined(this.ctrl) {
            this.ctrl.OnSantaHoloFadeTick(this.token);
        }
    }
}

public class SantaBodyBeatCallback extends DelayCallback {
    public let system: wref<SantaSystem>;
    public let eid: EntityID;
    public let token: Int32;
    public let entryId: Int32;
    public let instant: Bool;

    public func Call() -> Void {
        if IsDefined(this.system) {
            this.system.OnBodyBeatTick(this.eid, this.token, this.entryId, this.instant);
        }
    }
}

public class SantaRewardCardHideCallback extends DelayCallback {
    public let system: wref<SantaSystem>;
    public let token: Int32;

    public func Call() -> Void {
        if IsDefined(this.system) {
            this.system.HideRewardCardIfToken(this.token);
        }
    }
}

public class SantaCarolMusicCallback extends DelayCallback {
    public let system: wref<SantaSystem>;
    public let token: Int32;

    public func Call() -> Void {
        if IsDefined(this.system) {
            this.system.AdvanceCarolTrack(this.token);
        }
    }
}

public class SantaInputListener extends IScriptable {
    public let m_player: wref<PlayerPuppet>;

    protected cb func OnAction(action: ListenerAction, consumer: ListenerActionConsumer) -> Bool {
        if !IsDefined(this.m_player) {
            return false;
        }
        let sys: ref<SantaSystem> = SantaSystem.GetInstance(this.m_player.GetGame());
        if !IsDefined(sys) || sys.IsUiBlockingWorldInput() {
            return false;
        }
        let actName: CName = ListenerAction.GetName(action);

        // 1. Si hay menú de diálogo nativo abierto: captura total y navegación con debounce
        if sys.IsDialogActive() {
            if Equals(actName, n"ChoiceScrollUp")
                || Equals(actName, n"UI_MoveUp")
                || Equals(actName, n"dpad_up")
                || Equals(actName, n"UI_DPadUp")
                || Equals(actName, n"up_button")
                || Equals(actName, n"navigate_up")
                || Equals(actName, n"popup_navigate_up")
                || Equals(actName, n"option_switch_prev")
                || Equals(actName, n"NextWeapon")
                || Equals(actName, n"QuickMelee")
                || Equals(actName, n"UseConsumable")
                || Equals(actName, n"UseConsumable_Tutorial")
                || Equals(actName, n"DropCarriedObject")
                || Equals(actName, n"PickUpBodyFromTakedown") {
                if ListenerAction.IsButtonJustPressed(action) {
                    sys.NavigateDialog(-1);
                }
                ListenerActionConsumer.Consume(consumer);
                ListenerActionConsumer.DontSendReleaseEvent(consumer);
                return true;
            }
            if Equals(actName, n"ChoiceScrollDown")
                || Equals(actName, n"UI_MoveDown")
                || Equals(actName, n"dpad_down")
                || Equals(actName, n"UI_DPadDown")
                || Equals(actName, n"down_button")
                || Equals(actName, n"navigate_down")
                || Equals(actName, n"popup_navigate_down")
                || Equals(actName, n"option_switch_next")
                || Equals(actName, n"PreviousWeapon")
                || Equals(actName, n"IconicCyberware")
                || Equals(actName, n"CycleObjectives")
                || Equals(actName, n"CycleTrackedQuestEntry") {
                if ListenerAction.IsButtonJustPressed(action) {
                    sys.NavigateDialog(1);
                }
                ListenerActionConsumer.Consume(consumer);
                ListenerActionConsumer.DontSendReleaseEvent(consumer);
                return true;
            }
            if Equals(actName, n"mouse_wheel") {
                let wheelVal: Float = ListenerAction.GetValue(action);
                if wheelVal > 0.05 {
                    sys.NavigateDialog(-1);
                } else if wheelVal < -0.05 {
                    sys.NavigateDialog(1);
                }
                ListenerActionConsumer.Consume(consumer);
                return true;
            }
            if Equals(actName, n"Keyboard_1") || Equals(actName, n"WeaponSlot1") {
                if ListenerAction.IsButtonJustPressed(action) {
                    sys.SelectDialogChoiceIndex(0);
                }
                ListenerActionConsumer.Consume(consumer);
                ListenerActionConsumer.DontSendReleaseEvent(consumer);
                return true;
            }
            if Equals(actName, n"Keyboard_2") || Equals(actName, n"WeaponSlot2") {
                if ListenerAction.IsButtonJustPressed(action) {
                    sys.SelectDialogChoiceIndex(1);
                }
                ListenerActionConsumer.Consume(consumer);
                ListenerActionConsumer.DontSendReleaseEvent(consumer);
                return true;
            }
            if Equals(actName, n"Keyboard_3") || Equals(actName, n"WeaponSlot3") {
                if ListenerAction.IsButtonJustPressed(action) {
                    sys.SelectDialogChoiceIndex(2);
                }
                ListenerActionConsumer.Consume(consumer);
                ListenerActionConsumer.DontSendReleaseEvent(consumer);
                return true;
            }
            if Equals(actName, n"Keyboard_4") || Equals(actName, n"WeaponSlot4") {
                if ListenerAction.IsButtonJustPressed(action) {
                    sys.SelectDialogChoiceIndex(3);
                }
                ListenerActionConsumer.Consume(consumer);
                ListenerActionConsumer.DontSendReleaseEvent(consumer);
                return true;
            }
            if Equals(actName, n"PhoneInteract")
                || Equals(actName, n"NotificationOpen")
                || Equals(actName, n"NotificationOpenSMS") {
                ListenerActionConsumer.Consume(consumer);
                ListenerActionConsumer.DontSendReleaseEvent(consumer);
                return true;
            }
            if Equals(actName, n"Choice1") || Equals(actName, n"ChoiceApply") || Equals(actName, n"UI_Apply") {
                if ListenerAction.IsButtonJustPressed(action) {
                    sys.OnDialogConfirmPressed();
                } else if ListenerAction.IsButtonJustReleased(action) {
                    sys.ConfirmDialogSelection();
                }
                ListenerActionConsumer.Consume(consumer);
                return true;
            }
            return false;
        }

        // 2. Interacción del mundo (CP77-INV-02: Choice1 SOLO BUTTON_RELEASED, sin press-arm)
        if sys.IsSpeechActive() {
            if (Equals(actName, n"SceneFastForward") || Equals(actName, n"FastForward_Hold") || Equals(actName, n"Choice1")) && ListenerAction.IsButtonJustReleased(action) {
                if sys.TrySkipSpeech() {
                    ListenerActionConsumer.Consume(consumer);
                    return true;
                }
            }
            return false;
        }
        if sys.IsWorldInteractionShown() && Equals(actName, n"Choice1") {
            if ListenerAction.IsButtonJustPressed(action) {
                ListenerActionConsumer.Consume(consumer);
                return true;
            }
            if ListenerAction.IsButtonJustReleased(action) && sys.TryHandleWorldInteractionInput() {
                ListenerActionConsumer.Consume(consumer);
                return true;
            }
        }
        return false;
    }
}

// ---------------------------------------------------------------------------
// Sistema Principal
// ---------------------------------------------------------------------------

public class SantaSystem extends ScriptableSystem {
    // Coordenadas definitivas verificadas in-game (Heywood — The Glen)
    private let m_posRicky: Vector4;
    private let m_posClue1Burrito: Vector4;
    private let m_posClue2Terminal: Vector4;
    private let m_posClue3Gift: Vector4;
    private let m_posNicolas: Vector4;
    private let m_posAtm: Vector4;
    private let m_posAtmScav1: Vector4;
    private let m_posAtmScav2: Vector4;
    private let m_posConfKiosk: Vector4;
    private let m_posConfFuse1: Vector4;
    private let m_posConfFuse2: Vector4;
    private let m_posCarolRep: Vector4;
    private let m_posCarolB1: Vector4;
    private let m_posCarolB2: Vector4;
    private let m_posRepoGift: Vector4;
    private let m_posRepoNode: Vector4;
    private let m_posRepoAgent1: Vector4;
    private let m_posRepoAgent2: Vector4;
    private let m_posRelayConsole: Vector4;
    private let m_posBarbara: Vector4;
    private let m_posGuard1: Vector4;
    private let m_posGuard2: Vector4;
    private let m_posGuard3: Vector4;
    private let m_posNode1: Vector4;
    private let m_posNode2: Vector4;

    // Entidades dinámicas y anclas Workspot
    private let m_rickyId: EntityID;
    private let m_rickyWsId: EntityID;
    private let m_nicolasId: EntityID;
    private let m_nicolasWsId: EntityID;
    private let m_barbaraId: EntityID;
    private let m_barbaraWsId: EntityID;
    private let m_atmScav1Id: EntityID;
    private let m_atmScav2Id: EntityID;
    private let m_atmPropId: EntityID;
    private let m_confKioskPropId: EntityID;
    private let m_confFuse1PropId: EntityID;
    private let m_confFuse2PropId: EntityID;
    private let m_carolRepPropId: EntityID;
    private let m_carolB1PropId: EntityID;
    private let m_carolB2PropId: EntityID;
    private let m_repoAgent1Id: EntityID;
    private let m_repoAgent2Id: EntityID;
    private let m_repoGiftPropId: EntityID;
    private let m_repoNodePropId: EntityID;
    private let m_guard1Id: EntityID;
    private let m_guard2Id: EntityID;
    private let m_guard3Id: EntityID;
    private let m_clue2PropId: EntityID;
    private let m_clue3PropId: EntityID;
    private let m_node1PropId: EntityID;
    private let m_node2PropId: EntityID;
    private let m_consolePropId: EntityID;
    private let m_spawnedSpot1: Bool;
    private let m_spawnedSpot2: Bool;
    private let m_spawnedSpot3: Bool;
    private let m_spawnedSpot4: Bool;
    private let m_spawnedSpot5: Bool;
    private let m_spawnedSpot6: Bool;
    private let m_spawnedSpot7: Bool;
    private let m_rickyWsAttempts: Int32;
    private let m_rickyWsLastAt: Float;
    private let m_nicolasWsAttempts: Int32;
    private let m_nicolasWsLastAt: Float;
    private let m_barbaraWsAttempts: Int32;
    private let m_barbaraWsLastAt: Float;
    private let m_rickyLookAtActive: Bool;
    private let m_nicolasLookAtActive: Bool;
    private let m_barbaraLookAtActive: Bool;

    // Estado de arranque, ticks y audio
    private let m_booted: Bool;
    private let m_tickCount: Int32;
    private let m_tickLoopRunning: Bool;
    private let m_playerReady: Bool;
    private let m_interactionGuardUntil: Float;

    // Secuencia de voz, JALI Lip-Sync y subtítulos propios (CRUID monotónico)
    private let m_speechSteps: array<ref<SantaSpeechStep>>;
    private let m_speechToken: Int32;
    private let m_speechIndex: Int32;
    private let m_speechActive: Bool;
    private let m_speechStartedAt: Float;
    private let m_speechOnDoneAction: Int32; // 0=none, 1=hub1, 2=hub2, 3=hub3, 4=toTerm, 5=toGift, 6=endA, 7=endB, 8=endC, 9=toNicolas, 10=toRicky
    private let m_speechEvtName: CName;
    private let m_speechSpeakerEid: EntityID;
    private let m_speechResolvedSpk: CName;
    private let m_speechDelayId: DelayID;
    private let m_lipSlot: Int32;
    private let m_activeLipEntity: EntityID;
    private let m_bodyBeatToken: Int32;
    private let m_bodyGestureCursor: Int32;
    private let m_subSeq: Uint64;
    private let m_subToken: Int32;
    private let m_subActiveCruid: CRUID;
    private let m_subVisible: Bool;
    private let m_subDelayId: DelayID;

    // Ficha visual HUD de Recompensas
    private let m_rewardCard: wref<inkCanvas>;
    private let m_rewardCardTitle: wref<inkText>;
    private let m_rewardCardBody: wref<inkText>;
    private let m_rewardCardFooter: wref<inkText>;
    private let m_rewardCardToken: Int32;
    private let m_rewardCardVisible: Bool;

    // Menú de diálogo nativo
    private let m_dialogActive: Bool;
    private let m_dialogHubSeq: Int32;
    private let m_dialogCurrentHubId: Int32;
    private let m_dialogOptionIds: array<Int32>;
    private let m_dialogSelectedIdx: Int32;
    private let m_dialogOpenedAt: Float;
    private let m_lastDialogNavAt: Float;
    private let m_dialogConfirmArmed: Bool;
    private let m_dialogWidgetCtrl: wref<dialogWidgetGameController>;
    private let m_cachedDialogHubs: DialogChoiceHubs;

    // Rastreo de interacciones y prompt actual
    private let m_activePromptKind: Int32; // 0=none, 1=ricky, 2=clue1, 3=clue2, 4=clue3, 5=nicolas, 6=node1, 7=node2, 8=console
    private let m_interactionShown: Bool;
    private let m_interactionKind: Int32;
    private let m_interactionShownAt: Float;

    // Eventos de Actos II-A, II-B, II-C, II-D y III
    private let m_atmIntroPlayed: Bool;
    private let m_confIntroPlayed: Bool;
    private let m_carolIntroPlayed: Bool;
    private let m_repoIntroPlayed: Bool;
    private let m_relayIntroPlayed: Bool;
    private let m_stealthLinePlayed: Bool;
    private let m_combatLinePlayed: Bool;
    private let m_barbaraSurrendered: Bool;
    private let m_atmProvoked: Bool;
    private let m_repoProvoked: Bool;
    private let m_relayProvoked: Bool;
    private let m_ncpdSuppressed: Bool;
    private let m_spot3SpawnedAt: Float;
    private let m_spot4SpawnedAt: Float;
    private let m_spot5SpawnedAt: Float;

    // Música de villancicos cyberpunk (Burrito Machine -> Repetidor de Villancicos)
    private let m_carolMusicPlaying: Bool;
    private let m_carolMusicToken: Int32;
    private let m_carolMusicIndex: Int32;
    private let m_carolMusicCurrentTrack: CName;
    private let m_carolMusicDelayId: DelayID;
    private let m_carolMusicMutedByCet: Bool;

    // Videollamada de apertura (.bk2 doble capa: hablando / callado)
    private let m_holoCallActive: Bool;
    private let m_rickyCallSpeaking: Bool;
    private let m_activeCallPendingPickup: Bool;
    private let m_activeCallContact: CName;
    private let m_activeCallToken: Int32;
    private let m_vanillaCallCooldownUntil: Float;
    private let m_phoneAvatarCtrl: wref<HudPhoneAvatarController>;

    public static func GetInstance(game: GameInstance) -> ref<SantaSystem> {
        return GameInstance.GetScriptableSystemsContainer(game).Get(n"SantaV2077.SantaSystem") as SantaSystem;
    }

    private func OnAttach() -> Void {
        this.m_posRicky = new Vector4(-1414.42, -764.33, 11.79, 1.00);
        this.m_posClue1Burrito = new Vector4(-1410.74, -755.93, 11.85, 1.00);
        this.m_posClue2Terminal = new Vector4(-1416.80, -756.40, 11.79, 1.00);
        this.m_posClue3Gift = new Vector4(-1418.20, -760.50, 11.79, 1.00);
        this.m_posNicolas = new Vector4(-1529.58, -861.13, 7.68, 1.00);
        this.m_posAtm = new Vector4(-1216.20, -826.00, 9.88, 1.00);
        this.m_posAtmScav1 = new Vector4(-1214.20, -827.80, 9.88, 1.00);
        this.m_posAtmScav2 = new Vector4(-1218.20, -827.60, 9.88, 1.00);
        this.m_posConfKiosk = new Vector4(-1305.50, -828.00, 11.87, 1.00);
        this.m_posConfFuse1 = new Vector4(-1303.10, -829.80, 11.87, 1.00);
        this.m_posConfFuse2 = new Vector4(-1307.90, -829.60, 11.87, 1.00);
        this.m_posCarolRep = new Vector4(-1559.80, -917.50, 8.56, 1.00);
        this.m_posCarolB1 = new Vector4(-1557.20, -919.40, 8.56, 1.00);
        this.m_posCarolB2 = new Vector4(-1562.40, -919.20, 8.56, 1.00);
        this.m_posRepoGift = new Vector4(-1666.80, -881.30, 8.58, 1.00);
        this.m_posRepoNode = new Vector4(-1664.90, -879.80, 8.58, 1.00);
        this.m_posRepoAgent1 = new Vector4(-1664.60, -883.10, 8.58, 1.00);
        this.m_posRepoAgent2 = new Vector4(-1669.00, -882.90, 8.58, 1.00);
        this.m_posRelayConsole = new Vector4(-1625.98, -818.16, 7.74, 1.00);
        this.m_posBarbara = new Vector4(-1624.10, -816.40, 7.74, 1.00);
        this.m_posGuard1 = new Vector4(-1628.60, -820.10, 7.74, 1.00);
        this.m_posGuard2 = new Vector4(-1622.60, -821.20, 7.74, 1.00);
        this.m_posGuard3 = new Vector4(-1625.80, -822.40, 7.74, 1.00);
        this.m_posNode1 = new Vector4(-1628.20, -815.70, 7.74, 1.00);
        this.m_posNode2 = new Vector4(-1623.20, -814.90, 7.74, 1.00);
        this.m_dialogHubSeq = 0;
        this.m_lipSlot = 0;
        this.m_carolMusicPlaying = false;
        this.m_carolMusicToken = 0;
        this.m_carolMusicIndex = 0;
        this.m_carolMusicCurrentTrack = n"None";
        this.m_carolMusicDelayId = GetInvalidDelayID();
        this.m_carolMusicMutedByCet = false;
        this.m_booted = true;
    }

    private func OnDetach() -> Void {
        this.StopCarolMusic(false);
        this.SetNcpdSuppressed(false);
    }

    public final func OnPlayerVisible() -> Void {
        this.m_playerReady = true;
        if !this.m_tickLoopRunning {
            this.m_tickLoopRunning = true;
            this.m_tickCount = 0;
            this.ScheduleNextTick(0.25);
        }
        // Compatibilidad retroactiva v1.1.0: partidas completadas en v1.0.0 reciben el arsenal navideño una sola vez
        if this.GetCurrentStage() >= 90 && this.GetFact(n"santa_v2077_arsenal_v110_granted") == 0 {
            this.GrantHolidayArsenalv110();
        }
    }

    public final func SetDialogWidgetController(ctrl: wref<dialogWidgetGameController>) -> Void {
        this.m_dialogWidgetCtrl = ctrl;
    }

    public final func IsDialogActive() -> Bool = this.m_dialogActive;
    public final func IsSpeechActive() -> Bool = this.m_speechActive;
    public final func IsWorldInteractionShown() -> Bool = this.m_interactionShown && this.m_activePromptKind > 0;
    public final func IsUiBlockingWorldInput() -> Bool {
        let uiBB: ref<IBlackboard> = GameInstance.GetBlackboardSystem(this.GetGameInstance()).Get(GetAllBlackboardDefs().UI_System);
        return IsDefined(uiBB) && uiBB.GetBool(GetAllBlackboardDefs().UI_System.IsInMenu);
    }
    public final func IsOurDialogHubId(hubId: Int32) -> Bool = hubId <= -889950 && hubId >= -889989;
    public final func IsOurInteractionHubId(hubId: Int32) -> Bool = hubId == -889901;

    public final func IsActiveLipSyncEntity(eid: EntityID) -> Bool {
        return EntityID.IsDefined(this.m_activeLipEntity) && Equals(this.m_activeLipEntity, eid);
    }

    public final func GetCurrentStage() -> Int32 {
        let qs: ref<QuestsSystem> = GameInstance.GetQuestsSystem(this.GetGameInstance());
        return IsDefined(qs) ? qs.GetFact(n"santa_v2077_stage") : 0;
    }

    private final func SetStage(st: Int32) -> Void {
        let qs: ref<QuestsSystem> = GameInstance.GetQuestsSystem(this.GetGameInstance());
        if IsDefined(qs) { qs.SetFact(n"santa_v2077_stage", st); }
    }

    private final func GetFact(factName: CName) -> Int32 {
        let qs: ref<QuestsSystem> = GameInstance.GetQuestsSystem(this.GetGameInstance());
        return IsDefined(qs) ? qs.GetFact(factName) : 0;
    }

    private final func SetFact(factName: CName, val: Int32) -> Void {
        let qs: ref<QuestsSystem> = GameInstance.GetQuestsSystem(this.GetGameInstance());
        if IsDefined(qs) { qs.SetFact(factName, val); }
    }

    private final func GetLoc(key: CName, fallback: String) -> String {
        let s: String = GetLocalizedTextByKey(key);
        if Equals(s, "") || Equals(s, ToString(key)) { return fallback; }
        return s;
    }

    private final func ShowToast(msg: String) -> Void {
        let screenMsg: SimpleScreenMessage;
        screenMsg.isShown = true;
        screenMsg.duration = 4.80;
        screenMsg.message = msg;
        GameInstance.GetBlackboardSystem(this.GetGameInstance())
            .Get(GetAllBlackboardDefs().UI_Notifications)
            .SetVariant(GetAllBlackboardDefs().UI_Notifications.WarningMessage, ToVariant(screenMsg), true);
    }

    private final func SnapPosToFloor(pos: Vector4) -> Vector4 {
        let sqs: ref<SpatialQueriesSystem> = GameInstance.GetSpatialQueriesSystem(this.GetGameInstance());
        if !IsDefined(sqs) { return pos; }
        let startPos: Vector4 = new Vector4(pos.X, pos.Y, pos.Z + 0.55, 1.00);
        let endPos: Vector4 = new Vector4(pos.X, pos.Y, pos.Z - 1.80, 1.00);
        let hit: TraceResult;
        if sqs.SyncRaycastByCollisionGroup(startPos, endPos, n"Static", hit, true, false) && TraceResult.IsValid(hit) {
            if hit.position.Z >= pos.Z - 1.50 && hit.position.Z <= pos.Z + 0.45 {
                return new Vector4(pos.X, pos.Y, hit.position.Z + 0.03, 1.00);
            }
        }
        return pos;
    }

    private final func ScheduleNextTick(delaySec: Float) -> Void {
        let cb: ref<SantaTickCallback> = new SantaTickCallback();
        cb.system = this;
        GameInstance.GetDelaySystem(this.GetGameInstance()).DelayCallback(cb, delaySec, false);
    }

    public final func OnSantaTick() -> Void {
        let game: GameInstance = this.GetGameInstance();
        let player: ref<PlayerPuppet> = GameInstance.GetPlayerSystem(game).GetLocalPlayerMainGameObject() as PlayerPuppet;
        if !IsDefined(player) {
            this.ScheduleNextTick(0.60);
            return;
        }
        this.m_tickCount += 1;

        // Sincronía Audioware en arranque (ticks 1, 3, 7)
        if this.m_tickCount == 1 || this.m_tickCount == 3 || this.m_tickCount == 7 {
            SantaAudioBridge.SyncBackendState(game, true);
        }

        // Si el Estudio de Videollamada está abierto, no interferir con prompts de misión
        let studio: ref<SantaHolocallStudioSystem> = SantaHolocallStudioSystem.GetInstance(game);
        if IsDefined(studio) && studio.IsStudioActive() {
            if this.m_carolMusicPlaying { this.StopCarolMusic(false); }
            this.HideWorldInteraction();
            this.ScheduleNextTick(0.50);
            return;
        }

        // Protección Nueva Partida: esperar SceneTier == 1 y fin de prólogo -> Videollamada de Ricky
        if this.GetCurrentStage() == 0 && this.m_tickCount >= 6 {
            if this.IsSafeToAutoStart(player) {
                this.StartRickyOpeningVideocall(false);
            }
        }

        let stage: Int32 = this.GetCurrentStage();
        let pPos: Vector4 = player.GetWorldPosition();

        // Spawning bajo demanda por proximidad
        if stage >= 10 && stage <= 23 && Vector4.Distance(pPos, this.m_posRicky) <= 85.00 {
            this.EnsureSpot1Spawned();
        }
        if stage == 30 && Vector4.Distance(pPos, this.m_posNicolas) <= 95.00 {
            this.EnsureSpot2Spawned();
        }
        if stage == 32 && Vector4.Distance(pPos, this.m_posAtm) <= 95.00 {
            this.EnsureSpot4Spawned();
        }
        if stage == 33 && Vector4.Distance(pPos, this.m_posConfKiosk) <= 95.00 {
            this.EnsureSpot6Spawned();
        }
        if stage == 34 && Vector4.Distance(pPos, this.m_posCarolRep) <= 95.00 {
            this.EnsureSpot7Spawned();
        }
        if stage == 35 && Vector4.Distance(pPos, this.m_posRepoGift) <= 95.00 {
            this.EnsureSpot5Spawned();
        }
        if stage >= 40 && stage <= 50 && Vector4.Distance(pPos, this.m_posRelayConsole) <= 105.00 {
            this.EnsureSpot3Spawned();
        }

        // Protección selectiva NCPD únicamente dentro del perímetro de combate de nuestra misión
        let inCombatZone: Bool = (stage == 32 && Vector4.Distance(pPos, this.m_posAtm) <= 50.00)
            || (stage == 35 && Vector4.Distance(pPos, this.m_posRepoGift) <= 50.00)
            || (stage == 40 && Vector4.Distance(pPos, this.m_posRelayConsole) <= 55.00);
        this.SetNcpdSuppressed(inCombatZone);

        // Bucle automático de villancicos desde la Máquina de Burritos hasta silenciar el Repetidor
        if this.m_tickCount >= 2 {
            let wantCarols: Bool = this.ShouldPlayCarolMusic(stage);
            if wantCarols && !this.m_carolMusicPlaying {
                this.StartCarolMusic();
            } else if !wantCarols && this.m_carolMusicPlaying {
                this.StopCarolMusic(true);
            }
        }

        // Ocultar ficha de recompensas si el jugador abre menú de pausa/inventario
        if this.m_rewardCardVisible && this.IsUiBlockingWorldInput() {
            this.HideRewardCard();
        }

        // Mantener Workspots y LookAt suaves para Ricky, Nicolás Noel y Bárbara Cat
        if this.m_spawnedSpot1 && Vector4.Distance(pPos, this.m_posRicky) <= 35.00 {
            this.EnsureNpcInWorkspot(this.m_rickyId, this.m_rickyWsId, 1, player);
        }
        if this.m_spawnedSpot2 && Vector4.Distance(pPos, this.m_posNicolas) <= 35.00 {
            this.EnsureNpcInWorkspot(this.m_nicolasId, this.m_nicolasWsId, 2, player);
        }
        if this.m_spawnedSpot3 && Vector4.Distance(pPos, this.m_posBarbara) <= 45.00 {
            this.EnsureNpcInWorkspot(this.m_barbaraId, this.m_barbaraWsId, 3, player);
        }

        // Sincronizar visibilidad y capa TALK/IDLE de la videollamada holocall en cada tick
        if this.m_holoCallActive && !this.m_activeCallPendingPickup && IsDefined(this.m_phoneAvatarCtrl) {
            this.m_phoneAvatarCtrl.EnsureSantaRickyHoloVisible(this.m_rickyCallSpeaking);
        }

        // Lógica de Actos II-A, II-B, II-C, II-D y III
        if stage == 32 {
            this.TickAct2Atm(player, pPos);
        } else if stage == 33 {
            this.TickAct2Conf(pPos);
        } else if stage == 34 {
            this.TickAct2Carol(pPos);
        } else if stage == 35 {
            this.TickAct2Repo(player, pPos);
        } else if stage == 40 {
            this.TickAct3Relay(player, pPos);
        }

        // Actualizar prompt interactivo del mundo cuando no hay diálogo
        if !this.m_dialogActive {
            this.UpdateWorldPrompt(stage, pPos);
        } else {
            this.HideWorldInteraction();
            this.EnsureDialogVisible();
        }

        this.ScheduleNextTick(0.35);
    }

    private final func IsSafeToAutoStart(player: ref<PlayerPuppet>) -> Bool {
        let psmBB: ref<IBlackboard> = player.GetPlayerStateMachineBlackboard();
        if IsDefined(psmBB) {
            let tier: Int32 = psmBB.GetInt(GetAllBlackboardDefs().PlayerStateMachine.SceneTier);
            if tier != EnumInt(GameplayTier.Tier1_FullGameplay) { return false; }
        }
        let jm: ref<JournalManager> = GameInstance.GetJournalManager(this.GetGameInstance());
        if !IsDefined(jm) { return false; }
        let qVic: wref<JournalEntry> = jm.GetEntryByString("quests/main_quest/act_01/q001_01_victor", "gameJournalQuest");
        let qRes: wref<JournalEntry> = jm.GetEntryByString("quests/main_quest/act_01/q101_resurrection", "gameJournalQuest");
        if IsDefined(qVic) && NotEquals(jm.GetEntryState(qVic), gameJournalEntryState.Inactive) { return true; }
        if IsDefined(qRes) && NotEquals(jm.GetEntryState(qRes), gameJournalEntryState.Inactive) { return true; }
        return false;
    }

    // -----------------------------------------------------------------------
    // API CET de Pruebas Rápidas
    // -----------------------------------------------------------------------

    public final func StartQuestFromCET() -> Void {
        this.ResetQuestFromCET();
        this.ActivateStage(10, true);
        this.EnsureSpot1Spawned();
    }

    public final func PlayOpeningCallPreview() -> Void {
        this.StopSpeech();
        this.HideWorldInteraction();
        this.HideDialog();
        let seq: array<ref<SantaSpeechStep>>;
        ArrayPush(seq, this.MakeStep(n"santa_studio_ricky_01", n"ricky", 6.88));
        ArrayPush(seq, this.MakeStep(n"santa_studio_ricky_02", n"ricky", 6.72));
        ArrayPush(seq, this.MakeStep(n"santa_call_v_01", n"v", 5.80));
        this.StartSpeechSequence(seq, 10);
    }

    public final func RegisterPhoneAvatarController(ctrl: ref<HudPhoneAvatarController>) -> Void {
        this.m_phoneAvatarCtrl = ctrl;
    }

    public final func IsRickyVideocallActive() -> Bool = this.m_holoCallActive;
    public final func IsRickyCurrentlySpeakingInCall() -> Bool = this.m_rickyCallSpeaking;

    public final func SetRickyCallSpeaking(isSpeaking: Bool) -> Void {
        this.m_rickyCallSpeaking = isSpeaking;
        if IsDefined(this.m_phoneAvatarCtrl) {
            this.m_phoneAvatarCtrl.SetSantaRickyHoloSpeaking(isSpeaking);
        }
    }

    public final func IsVanillaPhoneBusy() -> Bool {
        let game: GameInstance = this.GetGameInstance();
        let simNow: Float = EngineTime.ToFloat(GameInstance.GetSimTime(game));
        let bb: ref<IBlackboard> = GameInstance.GetBlackboardSystem(game).Get(GetAllBlackboardDefs().UI_ComDevice);
        if IsDefined(bb) {
            let comDef: ref<UI_ComDeviceDef> = GetAllBlackboardDefs().UI_ComDevice;
            let info: PhoneCallInformation = FromVariant<PhoneCallInformation>(bb.GetVariant(comDef.PhoneCallInformation));
            let activeCall: Bool = IsNameValid(info.contactName) && NotEquals(info.contactName, n"None") && NotEquals(info.contactName, n"ricky_goya") && (Equals(info.callPhase, questPhoneCallPhase.IncomingCall) || Equals(info.callPhase, questPhoneCallPhase.StartCall));
            if activeCall {
                this.m_vanillaCallCooldownUntil = MaxF(this.m_vanillaCallCooldownUntil, simNow + 10.00);
                return true;
            }
            if bb.GetBool(comDef.isDisplayingMessage) || bb.GetBool(comDef.ContactsActive) || bb.GetBool(comDef.SmsMessengerActive) {
                this.m_vanillaCallCooldownUntil = MaxF(this.m_vanillaCallCooldownUntil, simNow + 4.00);
                return true;
            }
        }
        return simNow < this.m_vanillaCallCooldownUntil;
    }

    public final func StartRickyOpeningVideocall(isManualTrigger: Bool) -> Bool {
        if this.m_holoCallActive || this.m_speechActive || this.m_dialogActive {
            return false;
        }
        let game: GameInstance = this.GetGameInstance();
        if !isManualTrigger && (this.GetCurrentStage() > 0 || this.IsVanillaPhoneBusy()) {
            return false;
        }
        this.SetStage(5);
        let jm: ref<JournalManager> = GameInstance.GetJournalManager(game);
        if IsDefined(jm) {
            jm.ChangeEntryState("contacts/ricky_goya", "gameJournalContact", gameJournalEntryState.Active, JournalNotifyOption.DoNotNotify);
        }

        this.m_holoCallActive = true;
        this.m_rickyCallSpeaking = false;
        this.m_activeCallToken += 1;
        this.m_activeCallContact = n"ricky_goya";
        this.m_activeCallPendingPickup = true;

        let req: ref<questTriggerCallRequest> = new questTriggerCallRequest();
        req.caller = n"ricky_goya";
        req.addressee = n"player";
        req.callMode = questPhoneCallMode.Video;
        req.callPhase = questPhoneCallPhase.IncomingCall;
        req.isPlayerTriggered = false;
        req.isRejectable = true;
        req.showAvatar = true;
        req.visuals = questPhoneCallVisuals.Default;
        GameInstance.GetScriptableSystemsContainer(game).QueueRequest(req);

        let player: ref<PlayerPuppet> = GameInstance.GetPlayerSystem(game).GetLocalPlayerMainGameObject() as PlayerPuppet;
        if IsDefined(player) {
            GameObject.PlaySoundEvent(player, n"ui_phone_incoming_call");
        }
        return true;
    }

    public final func OnCustomCallPickedUp(contactName: CName, shouldBeRejected: Bool) -> Void {
        if !this.m_activeCallPendingPickup || NotEquals(contactName, this.m_activeCallContact) {
            return;
        }
        this.m_activeCallPendingPickup = false;
        let game: GameInstance = this.GetGameInstance();
        let player: ref<PlayerPuppet> = GameInstance.GetPlayerSystem(game).GetLocalPlayerMainGameObject() as PlayerPuppet;
        if IsDefined(player) {
            GameObject.PlaySoundEvent(player, n"ui_phone_incoming_call_stop");
        }
        if shouldBeRejected {
            this.EndRickyOpeningVideocall();
            this.ActivateStage(10, true);
            return;
        }
        let startReq: ref<questTriggerCallRequest> = new questTriggerCallRequest();
        startReq.caller = contactName;
        startReq.addressee = n"player";
        startReq.callMode = questPhoneCallMode.Video;
        startReq.callPhase = questPhoneCallPhase.StartCall;
        startReq.isPlayerTriggered = false;
        startReq.isRejectable = false;
        startReq.showAvatar = true;
        startReq.visuals = questPhoneCallVisuals.Default;
        GameInstance.GetScriptableSystemsContainer(game).QueueRequest(startReq);

        let seq: array<ref<SantaSpeechStep>>;
        ArrayPush(seq, this.MakeStep(n"santa_studio_ricky_01", n"ricky", 6.88));
        ArrayPush(seq, this.MakeStep(n"santa_studio_ricky_02", n"ricky", 6.72));
        ArrayPush(seq, this.MakeStep(n"santa_call_v_01", n"v", 5.80));
        this.StartSpeechSequence(seq, 10);
    }

    public final func EndRickyOpeningVideocall() -> Void {
        let game: GameInstance = this.GetGameInstance();
        this.m_activeCallPendingPickup = false;
        this.m_holoCallActive = false;
        this.m_rickyCallSpeaking = false;
        if Equals(this.m_activeCallContact, n"ricky_goya") {
            let endReq: ref<questTriggerCallRequest> = new questTriggerCallRequest();
            endReq.caller = n"ricky_goya";
            endReq.addressee = n"player";
            endReq.callMode = questPhoneCallMode.Video;
            endReq.callPhase = questPhoneCallPhase.EndCall;
            endReq.isPlayerTriggered = false;
            endReq.isRejectable = false;
            endReq.showAvatar = true;
            endReq.visuals = questPhoneCallVisuals.Default;
            GameInstance.GetScriptableSystemsContainer(game).QueueRequest(endReq);
            this.m_activeCallContact = n"None";
        }
        if IsDefined(this.m_phoneAvatarCtrl) {
            this.m_phoneAvatarCtrl.HideSantaRickyHoloFeed(true);
        }
    }

    public final func JumpToStageFromCET(st: Int32) -> Void {
        if this.m_holoCallActive { this.EndRickyOpeningVideocall(); }
        this.StopCarolMusic(false);
        this.StopSpeech();
        this.HideWorldInteraction();
        this.HideDialog();
        let targetSt: Int32 = st == 20 ? 21 : st;
        this.SetFact(n"santa_clue_1", targetSt >= 22 ? 1 : 0);
        this.SetFact(n"santa_clue_2", targetSt >= 23 ? 1 : 0);
        this.SetFact(n"santa_clue_3", targetSt >= 30 ? 1 : 0);
        this.SetFact(n"santa_atm_done", targetSt >= 33 ? 1 : 0);
        this.SetFact(n"santa_conf_f1", targetSt >= 34 ? 1 : 0);
        this.SetFact(n"santa_conf_f2", targetSt >= 34 ? 1 : 0);
        this.SetFact(n"santa_conf_done", targetSt >= 34 ? 1 : 0);
        this.SetFact(n"santa_carol_b1", targetSt >= 35 ? 1 : 0);
        this.SetFact(n"santa_carol_b2", targetSt >= 35 ? 1 : 0);
        this.SetFact(n"santa_carol_done", targetSt >= 35 ? 1 : 0);
        this.SetFact(n"santa_repo_done", targetSt >= 40 ? 1 : 0);
        this.SetFact(n"santa_node_1", targetSt >= 45 ? 1 : 0);
        this.SetFact(n"santa_node_2", targetSt >= 45 ? 1 : 0);
        this.SetNcpdSuppressed(false);
        this.HideRewardCard();
        this.m_atmIntroPlayed = false;
        this.m_confIntroPlayed = false;
        this.m_carolIntroPlayed = false;
        this.m_repoIntroPlayed = false;
        this.m_relayIntroPlayed = false;
        this.m_stealthLinePlayed = false;
        this.m_combatLinePlayed = false;
        this.m_atmProvoked = false;
        this.m_repoProvoked = false;
        this.m_relayProvoked = false;
        this.m_barbaraSurrendered = (targetSt >= 45);
        this.ActivateStage(targetSt, true);
        if targetSt <= 23 { this.EnsureSpot1Spawned(); }
        if targetSt == 30 { this.EnsureSpot2Spawned(); }
        if targetSt == 32 { this.EnsureSpot4Spawned(); }
        if targetSt == 33 { this.EnsureSpot6Spawned(); }
        if targetSt == 34 { this.EnsureSpot7Spawned(); }
        if targetSt == 35 { this.EnsureSpot5Spawned(); }
        if targetSt >= 40 && targetSt <= 50 { this.EnsureSpot3Spawned(); }
    }

    public final func ResetQuestFromCET() -> Void {
        if this.m_holoCallActive { this.EndRickyOpeningVideocall(); }
        this.m_carolMusicMutedByCet = false;
        this.StopCarolMusic(false);
        this.StopSpeech();
        this.HideWorldInteraction();
        this.HideDialog();
        this.HideRewardCard();
        this.SetNcpdSuppressed(false);
        this.DespawnAll();
        let jm: ref<JournalManager> = GameInstance.GetJournalManager(this.GetGameInstance());
        if IsDefined(jm) { this.DeactivateAllObjectives(jm); }
        this.SetStage(0);
        this.SetFact(n"santa_clue_1", 0);
        this.SetFact(n"santa_clue_2", 0);
        this.SetFact(n"santa_clue_3", 0);
        this.SetFact(n"santa_atm_done", 0);
        this.SetFact(n"santa_conf_f1", 0);
        this.SetFact(n"santa_conf_f2", 0);
        this.SetFact(n"santa_conf_done", 0);
        this.SetFact(n"santa_carol_b1", 0);
        this.SetFact(n"santa_carol_b2", 0);
        this.SetFact(n"santa_carol_done", 0);
        this.SetFact(n"santa_repo_done", 0);
        this.SetFact(n"santa_node_1", 0);
        this.SetFact(n"santa_node_2", 0);
        this.m_atmIntroPlayed = false;
        this.m_confIntroPlayed = false;
        this.m_carolIntroPlayed = false;
        this.m_repoIntroPlayed = false;
        this.m_relayIntroPlayed = false;
        this.m_stealthLinePlayed = false;
        this.m_combatLinePlayed = false;
        this.m_atmProvoked = false;
        this.m_repoProvoked = false;
        this.m_relayProvoked = false;
        this.m_spot3SpawnedAt = 0.00;
        this.m_spot4SpawnedAt = 0.00;
        this.m_spot5SpawnedAt = 0.00;
        this.m_barbaraSurrendered = false;
        this.m_activePromptKind = 0;
    }

    public final func SetNcpdSuppressed(suppress: Bool) -> Void {
        if Equals(suppress, this.m_ncpdSuppressed) { return; }
        this.m_ncpdSuppressed = suppress;
        let game: GameInstance = this.GetGameInstance();
        let req: ref<TogglePreventionSystem> = new TogglePreventionSystem();
        req.sourceName = n"SantaV2077";
        req.isActive = !suppress;
        let ps: ref<PreventionSystem> = GameInstance.GetScriptableSystemsContainer(game).Get(n"PreventionSystem") as PreventionSystem;
        if IsDefined(ps) {
            ps.QueueRequest(req);
        }
    }

    // -----------------------------------------------------------------------
    // Activación Journal & Pines GPS Amarillos (1 Objetivo = 1 Pin)
    // -----------------------------------------------------------------------

    public final func IsSantaQuestTrackedInJournal() -> Bool {
        let jm: ref<JournalManager> = GameInstance.GetJournalManager(this.GetGameInstance());
        if !IsDefined(jm) { return false; }
        let tracked: wref<JournalEntry> = jm.GetTrackedEntry();
        if !IsDefined(tracked) { return false; }
        let tid: String = tracked.GetId();
        return Equals(tid, "obj_01_ricky") || Equals(tid, "obj_02a_burrito") || Equals(tid, "obj_02b_terminal") || Equals(tid, "obj_02c_gift") || Equals(tid, "obj_03_nicolas") || Equals(tid, "obj_03b_atm") || Equals(tid, "obj_03b2_conf") || Equals(tid, "obj_03b3_carol") || Equals(tid, "obj_03c_repo") || Equals(tid, "obj_04_relay") || Equals(tid, "obj_04b_barbara") || Equals(tid, "obj_05_console");
    }

    private final func GetAllJournalPinPaths() -> array<String> {
        return [
            "quests/santa_v2077/santa_main/phase_main/obj_01_ricky/mp_01_ricky",
            "quests/santa_v2077/santa_main/phase_main/obj_02a_burrito/mp_02a_burrito",
            "quests/santa_v2077/santa_main/phase_main/obj_02b_terminal/mp_02b_terminal",
            "quests/santa_v2077/santa_main/phase_main/obj_02c_gift/mp_02c_gift",
            "quests/santa_v2077/santa_main/phase_main/obj_03_nicolas/mp_03_nicolas",
            "quests/santa_v2077/santa_main/phase_main/obj_03b_atm/mp_03b_atm",
            "quests/santa_v2077/santa_main/phase_main/obj_03b2_conf/mp_03b2_conf",
            "quests/santa_v2077/santa_main/phase_main/obj_03b3_carol/mp_03b3_carol",
            "quests/santa_v2077/santa_main/phase_main/obj_03c_repo/mp_03c_repo",
            "quests/santa_v2077/santa_main/phase_main/obj_04_relay/mp_04_relay",
            "quests/santa_v2077/santa_main/phase_main/obj_04b_barbara/mp_04b_barbara",
            "quests/santa_v2077/santa_main/phase_main/obj_05_console/mp_05_console"
        ];
    }

    public final func IsSantaJournalMappin(mappin: wref<IMappin>) -> Bool {
        if !IsDefined(mappin) || !mappin.IsQuestMappin() { return false; }
        let qm: wref<QuestMappin> = mappin as QuestMappin;
        if !IsDefined(qm) { return false; }
        let jm: ref<JournalManager> = GameInstance.GetJournalManager(this.GetGameInstance());
        if !IsDefined(jm) { return false; }
        let hash: Uint32 = qm.GetJournalPathHash();
        for pp in this.GetAllJournalPinPaths() {
            let pinEntry: wref<JournalEntry> = jm.GetEntryByString(pp, "gameJournalQuestMapPin");
            if IsDefined(pinEntry) && Equals(Cast<Uint32>(jm.GetEntryHash(pinEntry)), hash) {
                return true;
            }
        }
        return false;
    }

    private final func DeactivateAllObjectives(jm: ref<JournalManager>) -> Void {
        let pPath: String = "quests/santa_v2077/santa_main/phase_main";
        let allObjs: array<String> = [
            pPath + "/obj_01_ricky",
            pPath + "/obj_02a_burrito",
            pPath + "/obj_02b_terminal",
            pPath + "/obj_02c_gift",
            pPath + "/obj_03_nicolas",
            pPath + "/obj_03b_atm",
            pPath + "/obj_03b2_conf",
            pPath + "/obj_03b3_carol",
            pPath + "/obj_03c_repo",
            pPath + "/obj_04_relay",
            pPath + "/obj_04b_barbara",
            pPath + "/obj_05_console"
        ];
        for ao in allObjs {
            jm.ChangeEntryState(ao, "gameJournalQuestObjective", gameJournalEntryState.Inactive, JournalNotifyOption.DoNotNotify);
        }
        for ap in this.GetAllJournalPinPaths() {
            jm.ChangeEntryState(ap, "gameJournalQuestMapPin", gameJournalEntryState.Inactive, JournalNotifyOption.DoNotNotify);
        }
    }

    private final func ActivateStage(stage: Int32, notify: Bool) -> Void {
        this.SetStage(stage);
        let qPath: String = "quests/santa_v2077/santa_main";
        let pPath: String = "quests/santa_v2077/santa_main/phase_main";
        let jm: ref<JournalManager> = GameInstance.GetJournalManager(this.GetGameInstance());
        if !IsDefined(jm) { return; }

        this.DeactivateAllObjectives(jm);

        if stage >= 91 && stage <= 93 {
            jm.ChangeEntryState(pPath + "/obj_05_console", "gameJournalQuestObjective", gameJournalEntryState.Succeeded, JournalNotifyOption.DoNotNotify);
            if stage == 91 { jm.ChangeEntryState(pPath + "/desc_done_a", "gameJournalQuestDescription", gameJournalEntryState.Active, JournalNotifyOption.DoNotNotify); }
            if stage == 92 { jm.ChangeEntryState(pPath + "/desc_done_b", "gameJournalQuestDescription", gameJournalEntryState.Active, JournalNotifyOption.DoNotNotify); }
            if stage == 93 { jm.ChangeEntryState(pPath + "/desc_done_c", "gameJournalQuestDescription", gameJournalEntryState.Active, JournalNotifyOption.DoNotNotify); }
            jm.ChangeEntryState(qPath, "gameJournalQuest", gameJournalEntryState.Succeeded, JournalNotifyOption.Notify);
            return;
        }

        jm.ChangeEntryState(qPath, "gameJournalQuest", gameJournalEntryState.Active, JournalNotifyOption.DoNotNotify);
        jm.ChangeEntryState(pPath, "gameJournalQuestPhase", gameJournalEntryState.Active, JournalNotifyOption.DoNotNotify);

        let objId: String = "obj_01_ricky";
        let descId: String = "desc_01_ricky";
        let pinId: String = "mp_01_ricky";
        if stage == 21 { objId = "obj_02a_burrito"; descId = "desc_02a_burrito"; pinId = "mp_02a_burrito"; }
        else if stage == 22 { objId = "obj_02b_terminal"; descId = "desc_02b_terminal"; pinId = "mp_02b_terminal"; }
        else if stage == 23 { objId = "obj_02c_gift"; descId = "desc_02c_gift"; pinId = "mp_02c_gift"; }
        else if stage == 30 { objId = "obj_03_nicolas"; descId = "desc_03_nicolas"; pinId = "mp_03_nicolas"; }
        else if stage == 32 { objId = "obj_03b_atm"; descId = "desc_03b_atm"; pinId = "mp_03b_atm"; }
        else if stage == 33 { objId = "obj_03b2_conf"; descId = "desc_03b2_conf"; pinId = "mp_03b2_conf"; }
        else if stage == 34 { objId = "obj_03b3_carol"; descId = "desc_03b3_carol"; pinId = "mp_03b3_carol"; }
        else if stage == 35 { objId = "obj_03c_repo"; descId = "desc_03c_repo"; pinId = "mp_03c_repo"; }
        else if stage == 40 { objId = "obj_04_relay"; descId = "desc_04_relay"; pinId = "mp_04_relay"; }
        else if stage == 45 { objId = "obj_04b_barbara"; descId = "desc_04b_barbara"; pinId = "mp_04b_barbara"; }
        else if stage == 50 { objId = "obj_05_console"; descId = "desc_05_console"; pinId = "mp_05_console"; }

        let objPath: String = pPath + "/" + objId;
        jm.ChangeEntryState(objPath + "/" + descId, "gameJournalQuestDescription", gameJournalEntryState.Active, JournalNotifyOption.DoNotNotify);
        jm.ChangeEntryState(objPath + "/" + pinId, "gameJournalQuestMapPin", gameJournalEntryState.Active, JournalNotifyOption.DoNotNotify);
        jm.ChangeEntryState(objPath, "gameJournalQuestObjective", gameJournalEntryState.Active, notify ? JournalNotifyOption.Notify : JournalNotifyOption.DoNotNotify);
        if notify || this.IsSantaQuestTrackedInJournal() {
            let newOe: wref<JournalEntry> = jm.GetEntryByString(objPath, "gameJournalQuestObjective");
            if IsDefined(newOe) { jm.TrackEntry(newOe); }
        }
    }

    // -----------------------------------------------------------------------
    // Spawn & Despawn de NPCs, Anclas Workspot y Props
    // -----------------------------------------------------------------------

    private final func SpawnNpc(recordId: TweakDBID, tag: CName, pos: Vector4, yaw: Float) -> EntityID {
        let des: ref<DynamicEntitySystem> = GameInstance.GetDynamicEntitySystem();
        if !IsDefined(des) {
            let empty: EntityID;
            return empty;
        }
        des.DeleteTagged(tag);
        let spec: ref<DynamicEntitySpec> = new DynamicEntitySpec();
        spec.recordID = recordId;
        spec.appearanceName = n"default";
        spec.position = this.SnapPosToFloor(pos);
        let rot: EulerAngles;
        rot.Yaw = yaw;
        spec.orientation = EulerAngles.ToQuat(rot);
        spec.persistState = false;
        spec.persistSpawn = false;
        spec.alwaysSpawned = true;
        spec.spawnInView = true;
        spec.active = true;
        spec.tags = [n"SantaV2077_NPC", tag];
        return des.CreateEntity(spec);
    }

    private final func SpawnEnemyNpc(recordId: TweakDBID, tag: CName, pos: Vector4, yaw: Float) -> EntityID {
        let des: ref<DynamicEntitySystem> = GameInstance.GetDynamicEntitySystem();
        if !IsDefined(des) {
            let empty: EntityID;
            return empty;
        }
        des.DeleteTagged(tag);
        let spec: ref<DynamicEntitySpec> = new DynamicEntitySpec();
        spec.recordID = recordId;
        // No fijar appearanceName = n"default" en plantillas vanilla armadas/bandas
        spec.position = this.SnapPosToFloor(pos);
        let rot: EulerAngles;
        rot.Yaw = yaw;
        spec.orientation = EulerAngles.ToQuat(rot);
        spec.persistState = false;
        spec.persistSpawn = false;
        spec.alwaysSpawned = true;
        spec.spawnInView = true;
        spec.active = true;
        spec.tags = [n"SantaV2077_NPC", tag];
        return des.CreateEntity(spec);
    }

    private final func EnsureEnemyHostile(id: EntityID, player: ref<PlayerPuppet>, groupName: CName, triggerCombat: Bool) -> Void {
        if !EntityID.IsDefined(id) || !IsDefined(player) { return; }
        let des: ref<DynamicEntitySystem> = GameInstance.GetDynamicEntitySystem();
        if !IsDefined(des) || !des.IsManaged(id) || !des.IsSpawned(id) { return; }
        let npc: ref<NPCPuppet> = des.GetEntity(id) as NPCPuppet;
        if !IsDefined(npc) || !npc.IsAttached() || npc.IsDead() { return; }
        let att: ref<AttitudeAgent> = npc.GetAttitudeAgent();
        if IsDefined(att) {
            att.SetAttitudeGroup(groupName);
            att.SetAttitudeTowards(player.GetAttitudeAgent(), EAIAttitude.AIA_Hostile);
        }
        if triggerCombat {
            NPCPuppet.ChangeHighLevelState(npc, gamedataNPCHighLevelState.Combat);
            let ttc: ref<TargetTrackerComponent> = npc.GetTargetTrackerComponent();
            if IsDefined(ttc) {
                ttc.AddThreat(player, true, player.GetWorldPosition(), 1.00, 14.00, false);
            }
            let reactComp: ref<ReactionManagerComponent> = npc.GetStimReactionComponent();
            if IsDefined(reactComp) {
                reactComp.TriggerCombat(player);
            }
        }
    }

    private final func SpawnProp(templatePath: ResRef, tag: CName, pos: Vector4, yaw: Float) -> EntityID {
        let des: ref<DynamicEntitySystem> = GameInstance.GetDynamicEntitySystem();
        if !IsDefined(des) {
            let empty: EntityID;
            return empty;
        }
        des.DeleteTagged(tag);
        let spec: ref<DynamicEntitySpec> = new DynamicEntitySpec();
        spec.templatePath = templatePath;
        spec.position = this.SnapPosToFloor(pos);
        let rot: EulerAngles;
        rot.Yaw = yaw;
        spec.orientation = EulerAngles.ToQuat(rot);
        spec.persistState = false;
        spec.persistSpawn = false;
        spec.alwaysSpawned = true;
        spec.spawnInView = true;
        spec.active = true;
        spec.tags = [tag];
        return des.CreateEntity(spec);
    }

    private final func ApplyNpcLookAt(npc: ref<NPCPuppet>, target: ref<GameObject>) -> Bool {
        if !IsDefined(npc) || !IsDefined(target) || npc.IsDead() { return false; }
        let lookEvt: ref<LookAtAddEvent> = new LookAtAddEvent();
        lookEvt.SetEntityTarget(target, n"pla_default_tgt", new Vector4(0.00, 0.00, 0.00, 0.00));
        lookEvt.SetStyle(animLookAtStyle.Normal);
        lookEvt.request.transitionSpeed = 60.00;
        lookEvt.request.limits.softLimitDegrees = 360.00;
        lookEvt.request.limits.hardLimitDegrees = 270.00;
        lookEvt.request.limits.backLimitDegrees = 210.00;
        lookEvt.request.limits.hardLimitDistance = GetLookAtLimitDistanceValue(animLookAtLimitDistanceType.None);
        lookEvt.request.calculatePositionInParentSpace = true;
        lookEvt.bodyPart = n"Eyes";
        let parts: array<LookAtPartRequest>;
        let headReq: LookAtPartRequest;
        headReq.partName = n"Head"; headReq.weight = 0.88; headReq.suppress = 0.72; headReq.mode = 0;
        ArrayPush(parts, headReq);
        let chestReq: LookAtPartRequest;
        chestReq.partName = n"Chest"; chestReq.weight = 0.45; chestReq.suppress = 0.65; chestReq.mode = 0;
        ArrayPush(parts, chestReq);
        lookEvt.SetAdditionalPartsArray(parts);
        npc.QueueEvent(lookEvt);
        return true;
    }

    private final func EnsureNpcInWorkspot(npcId: EntityID, wsId: EntityID, slotKind: Int32, player: ref<PlayerPuppet>) -> Void {
        if !EntityID.IsDefined(npcId) || !EntityID.IsDefined(wsId) { return; }
        let game: GameInstance = this.GetGameInstance();
        let des: ref<DynamicEntitySystem> = GameInstance.GetDynamicEntitySystem();
        if !IsDefined(des) || !des.IsSpawned(npcId) || !des.IsSpawned(wsId) { return; }
        let npc: ref<NPCPuppet> = des.GetEntity(npcId) as NPCPuppet;
        let anchor: ref<GameObject> = des.GetEntity(wsId) as GameObject;
        let ws: ref<WorkspotGameSystem> = GameInstance.GetWorkspotSystem(game);
        if !IsDefined(npc) || npc.IsDead() || !IsDefined(anchor) || !IsDefined(ws) { return; }

        let gms: ref<GodModeSystem> = GameInstance.GetGodModeSystem(game);
        if IsDefined(gms) {
            gms.AddGodMode(npcId, gameGodModeType.Immortal, n"SantaV2077");
        }
        npc.SantaDisableVanillaInteraction();

        if ws.IsActorInWorkspot(npc) {
            if slotKind == 1 && !this.m_rickyLookAtActive {
                this.m_rickyLookAtActive = this.ApplyNpcLookAt(npc, player);
            } else if slotKind == 2 && !this.m_nicolasLookAtActive {
                this.m_nicolasLookAtActive = this.ApplyNpcLookAt(npc, player);
            } else if slotKind == 3 && !this.m_barbaraLookAtActive {
                this.m_barbaraLookAtActive = this.ApplyNpcLookAt(npc, player);
            }
            return;
        }

        let nowSim: Float = EngineTime.ToFloat(GameInstance.GetSimTime(game));
        let attempts: Int32 = (slotKind == 1) ? this.m_rickyWsAttempts : ((slotKind == 2) ? this.m_nicolasWsAttempts : this.m_barbaraWsAttempts);
        let lastAt: Float = (slotKind == 1) ? this.m_rickyWsLastAt : ((slotKind == 2) ? this.m_nicolasWsLastAt : this.m_barbaraWsLastAt);
        let interval: Float = attempts <= 5 ? 0.50 : 2.50;
        if (nowSim - lastAt) < interval { return; }

        NPCPuppet.ChangeHighLevelState(npc, gamedataNPCHighLevelState.Relaxed);
        NPCPuppet.ChangeStanceState(npc, gamedataNPCStanceState.Stand);
        let tier: Int32 = (attempts % 3) + 1;
        if tier == 1 {
            ws.PlayInDeviceSimple(anchor, npc, false, n"workspot", n"None", n"None", 0.00, WorkspotSlidingBehaviour.PlayAtResourcePosition);
        } else if tier == 2 {
            ws.PlayInDevice(anchor, npc, n"lockedCamera", n"workspot", n"None", n"None", 0.00, WorkspotSlidingBehaviour.PlayAtResourcePosition);
        } else {
            ws.PlayNpcInWorkspot(npc, anchor, anchor, n"workspot", n"None", 0.00);
        }
        if slotKind == 1 {
            this.m_rickyWsAttempts = attempts + 1;
            this.m_rickyWsLastAt = nowSim;
        } else if slotKind == 2 {
            this.m_nicolasWsAttempts = attempts + 1;
            this.m_nicolasWsLastAt = nowSim;
        } else {
            this.m_barbaraWsAttempts = attempts + 1;
            this.m_barbaraWsLastAt = nowSim;
        }
    }

    private final func EnsureSpot1Spawned() -> Void {
        if this.m_spawnedSpot1 { return; }
        this.m_spawnedSpot1 = true;
        this.m_rickyLookAtActive = false;
        this.m_rickyWsAttempts = 0;
        this.m_rickyWsLastAt = 0.00;
        this.m_rickyId = this.SpawnNpc(t"Character.SantaV2077_RickyGoya", n"SantaV2077_Ricky", this.m_posRicky, 15.3);
        this.m_rickyWsId = this.SpawnProp(r"santa_v2077\\entities\\santa_ws_ricky.ent", n"SantaV2077_RickyWS", this.m_posRicky, 15.3);
        this.m_clue2PropId = this.SpawnProp(r"santa_v2077\\entities\\santa_prop_terminal.ent", n"SantaV2077_Clue2Term", this.m_posClue2Terminal, 195.0);
        this.m_clue3PropId = this.SpawnProp(r"santa_v2077\\entities\\santa_prop_gift.ent", n"SantaV2077_Clue3Gift", this.m_posClue3Gift, 42.0);
    }

    private final func EnsureSpot2Spawned() -> Void {
        if this.m_spawnedSpot2 { return; }
        this.m_spawnedSpot2 = true;
        this.m_nicolasLookAtActive = false;
        this.m_nicolasWsAttempts = 0;
        this.m_nicolasWsLastAt = 0.00;
        this.m_nicolasId = this.SpawnNpc(t"Character.SantaV2077_NicolasNoel", n"SantaV2077_Nicolas", this.m_posNicolas, 105.9);
        this.m_nicolasWsId = this.SpawnProp(r"santa_v2077\\entities\\santa_ws_nicolas.ent", n"SantaV2077_NicolasWS", this.m_posNicolas, 105.9);
    }

    private final func EnsureSpot4Spawned() -> Void {
        if this.m_spawnedSpot4 { return; }
        this.m_spawnedSpot4 = true;
        this.m_atmProvoked = false;
        this.m_spot4SpawnedAt = EngineTime.ToFloat(GameInstance.GetSimTime(this.GetGameInstance()));
        this.m_atmScav1Id = this.SpawnEnemyNpc(t"Character.SantaV2077_AtmScav_1", n"SantaV2077_AtmScav1", this.m_posAtmScav1, 180.0);
        this.m_atmScav2Id = this.SpawnEnemyNpc(t"Character.SantaV2077_AtmScav_2", n"SantaV2077_AtmScav2", this.m_posAtmScav2, 160.0);
        this.m_atmPropId = this.SpawnProp(r"santa_v2077\\entities\\santa_prop_terminal.ent", n"SantaV2077_AtmProp", this.m_posAtm, 180.0);
    }

    private final func EnsureSpot6Spawned() -> Void {
        if this.m_spawnedSpot6 { return; }
        this.m_spawnedSpot6 = true;
        this.m_confKioskPropId = this.SpawnProp(r"base\\gameplay\\devices\\advertising\\bilboard_devices\\kiosk\\small_vending_machine_a_straight.ent", n"SantaV2077_ConfKiosk", this.m_posConfKiosk, 180.0);
        this.m_confFuse1PropId = this.SpawnProp(r"base\\gameplay\\devices\\explosives\\explosive_server.ent", n"SantaV2077_ConfFuse1", this.m_posConfFuse1, 180.0);
        this.m_confFuse2PropId = this.SpawnProp(r"base\\gameplay\\devices\\explosives\\explosive_server.ent", n"SantaV2077_ConfFuse2", this.m_posConfFuse2, 180.0);
    }

    private final func EnsureSpot7Spawned() -> Void {
        if this.m_spawnedSpot7 { return; }
        this.m_spawnedSpot7 = true;
        this.m_carolRepPropId = this.SpawnProp(r"santa_v2077\\entities\\santa_prop_terminal.ent", n"SantaV2077_CarolRep", this.m_posCarolRep, 180.0);
        this.m_carolB1PropId = this.SpawnProp(r"base\\gameplay\\devices\\explosives\\explosive_server.ent", n"SantaV2077_CarolB1", this.m_posCarolB1, 180.0);
        this.m_carolB2PropId = this.SpawnProp(r"base\\gameplay\\devices\\explosives\\explosive_server.ent", n"SantaV2077_CarolB2", this.m_posCarolB2, 180.0);
    }

    private final func EnsureSpot5Spawned() -> Void {
        if this.m_spawnedSpot5 { return; }
        this.m_spawnedSpot5 = true;
        this.m_repoProvoked = false;
        this.m_spot5SpawnedAt = EngineTime.ToFloat(GameInstance.GetSimTime(this.GetGameInstance()));
        this.m_repoAgent1Id = this.SpawnEnemyNpc(t"Character.SantaV2077_RepoAgent_1", n"SantaV2077_RepoAgent1", this.m_posRepoAgent1, 185.0);
        this.m_repoAgent2Id = this.SpawnEnemyNpc(t"Character.SantaV2077_RepoAgent_2", n"SantaV2077_RepoAgent2", this.m_posRepoAgent2, 165.0);
        this.m_repoGiftPropId = this.SpawnProp(r"santa_v2077\\entities\\santa_prop_gift.ent", n"SantaV2077_RepoGift", this.m_posRepoGift, 35.0);
        this.m_repoNodePropId = this.SpawnProp(r"base\\gameplay\\devices\\explosives\\explosive_server.ent", n"SantaV2077_RepoNode", this.m_posRepoNode, 35.0);
    }

    private final func EnsureSpot3Spawned() -> Void {
        if this.m_spawnedSpot3 { return; }
        this.m_spawnedSpot3 = true;
        this.m_relayProvoked = false;
        this.m_spot3SpawnedAt = EngineTime.ToFloat(GameInstance.GetSimTime(this.GetGameInstance()));
        this.m_barbaraLookAtActive = false;
        this.m_barbaraWsAttempts = 0;
        this.m_barbaraWsLastAt = 0.00;
        this.m_barbaraId = this.SpawnNpc(t"Character.SantaV2077_BarbaraCat", n"SantaV2077_Barbara", this.m_posBarbara, 220.0);
        this.m_barbaraWsId = this.SpawnProp(r"santa_v2077\\entities\\santa_ws_barbara.ent", n"SantaV2077_BarbaraWS", this.m_posBarbara, 220.0);
        this.m_guard1Id = this.SpawnEnemyNpc(t"Character.SantaV2077_BrandGuard_1", n"SantaV2077_Guard1", this.m_posGuard1, 190.0);
        this.m_guard2Id = this.SpawnEnemyNpc(t"Character.SantaV2077_BrandGuard_2", n"SantaV2077_Guard2", this.m_posGuard2, 250.0);
        this.m_guard3Id = this.SpawnEnemyNpc(t"Character.SantaV2077_BrandGuard_3", n"SantaV2077_Guard3", this.m_posGuard3, 220.0);
        this.m_node1PropId = this.SpawnProp(r"base\\gameplay\\devices\\explosives\\explosive_server.ent", n"SantaV2077_Node1", this.m_posNode1, 40.5);
        this.m_node2PropId = this.SpawnProp(r"base\\gameplay\\devices\\explosives\\explosive_server.ent", n"SantaV2077_Node2", this.m_posNode2, 40.5);
        this.m_consolePropId = this.SpawnProp(r"base\\gameplay\\devices\\advertising\\bilboard_devices\\kiosk\\small_vending_machine_a_straight.ent", n"SantaV2077_Console", this.m_posRelayConsole, 40.5);
    }

    private final func DespawnAll() -> Void {
        let des: ref<DynamicEntitySystem> = GameInstance.GetDynamicEntitySystem();
        if IsDefined(des) {
            des.DeleteTagged(n"SantaV2077_Ricky");
            des.DeleteTagged(n"SantaV2077_RickyWS");
            des.DeleteTagged(n"SantaV2077_Nicolas");
            des.DeleteTagged(n"SantaV2077_NicolasWS");
            des.DeleteTagged(n"SantaV2077_Barbara");
            des.DeleteTagged(n"SantaV2077_BarbaraWS");
            des.DeleteTagged(n"SantaV2077_AtmScav1");
            des.DeleteTagged(n"SantaV2077_AtmScav2");
            des.DeleteTagged(n"SantaV2077_AtmProp");
            des.DeleteTagged(n"SantaV2077_ConfKiosk");
            des.DeleteTagged(n"SantaV2077_ConfFuse1");
            des.DeleteTagged(n"SantaV2077_ConfFuse2");
            des.DeleteTagged(n"SantaV2077_CarolRep");
            des.DeleteTagged(n"SantaV2077_CarolB1");
            des.DeleteTagged(n"SantaV2077_CarolB2");
            des.DeleteTagged(n"SantaV2077_RepoAgent1");
            des.DeleteTagged(n"SantaV2077_RepoAgent2");
            des.DeleteTagged(n"SantaV2077_RepoGift");
            des.DeleteTagged(n"SantaV2077_RepoNode");
            des.DeleteTagged(n"SantaV2077_Guard1");
            des.DeleteTagged(n"SantaV2077_Guard2");
            des.DeleteTagged(n"SantaV2077_Guard3");
            des.DeleteTagged(n"SantaV2077_Clue2Term");
            des.DeleteTagged(n"SantaV2077_Clue3Gift");
            des.DeleteTagged(n"SantaV2077_Node1");
            des.DeleteTagged(n"SantaV2077_Node2");
            des.DeleteTagged(n"SantaV2077_Console");
        }
        this.m_spawnedSpot1 = false;
        this.m_spawnedSpot2 = false;
        this.m_spawnedSpot3 = false;
        this.m_spawnedSpot4 = false;
        this.m_spawnedSpot5 = false;
        this.m_spawnedSpot6 = false;
        this.m_spawnedSpot7 = false;
        this.m_rickyLookAtActive = false;
        this.m_nicolasLookAtActive = false;
        this.m_barbaraLookAtActive = false;
        this.m_atmProvoked = false;
        this.m_repoProvoked = false;
        this.m_relayProvoked = false;
        this.m_spot3SpawnedAt = 0.00;
        this.m_spot4SpawnedAt = 0.00;
        this.m_spot5SpawnedAt = 0.00;
    }

    private final func IsPlayerScanning(player: ref<PlayerPuppet>) -> Bool {
        if !IsDefined(player) { return false; }
        let psmBB: ref<IBlackboard> = player.GetPlayerStateMachineBlackboard();
        return IsDefined(psmBB) && psmBB.GetInt(GetAllBlackboardDefs().PlayerStateMachine.Vision) == EnumInt(gamePSMVision.Focus);
    }

    private final func IsNpcNeutralized(eid: EntityID, arenaCenter: Vector4, spawnedAt: Float) -> Bool {
        if !EntityID.IsDefined(eid) { return true; }
        let game: GameInstance = this.GetGameInstance();
        let des: ref<DynamicEntitySystem> = GameInstance.GetDynamicEntitySystem();
        if !IsDefined(des) || !des.IsManaged(eid) { return true; }
        let nowSim: Float = EngineTime.ToFloat(GameInstance.GetSimTime(game));
        let elapsed: Float = spawnedAt > 0.00 ? (nowSim - spawnedAt) : 10.00;
        if !des.IsSpawned(eid) { return elapsed > 3.50; }
        let npc: ref<NPCPuppet> = des.GetEntity(eid) as NPCPuppet;
        if !IsDefined(npc) || npc.IsDead() || ScriptedPuppet.IsDefeated(npc) || ScriptedPuppet.IsUnconscious(npc) || !ScriptedPuppet.IsActive(npc) {
            return true;
        }
        return Vector4.Distance(npc.GetWorldPosition(), arenaCenter) > 40.00 && elapsed > 4.00;
    }

    private final func IsEnemyProvoked(eid: EntityID, arenaCenter: Vector4, spawnedAt: Float) -> Bool {
        if this.IsNpcNeutralized(eid, arenaCenter, spawnedAt) { return true; }
        let game: GameInstance = this.GetGameInstance();
        let des: ref<DynamicEntitySystem> = GameInstance.GetDynamicEntitySystem();
        if !IsDefined(des) || !des.IsManaged(eid) || !des.IsSpawned(eid) { return false; }
        let npc: ref<NPCPuppet> = des.GetEntity(eid) as NPCPuppet;
        if !IsDefined(npc) { return false; }
        if NPCPuppet.IsInCombat(npc) { return true; }
        let pools: ref<StatPoolsSystem> = GameInstance.GetStatPoolsSystem(game);
        if IsDefined(pools) {
            let hpPct: Float = pools.GetStatPoolValue(Cast<StatsObjectID>(eid), gamedataStatPoolType.Health, true);
            if hpPct < 98.00 { return true; }
        }
        return false;
    }

    private final func IsPlayerStandingInEnemyFace(eid: EntityID, pPos: Vector4, arenaCenter: Vector4, isCrouching: Bool, isScanning: Bool, spawnedAt: Float) -> Bool {
        if isCrouching || isScanning || this.IsNpcNeutralized(eid, arenaCenter, spawnedAt) { return false; }
        let game: GameInstance = this.GetGameInstance();
        let nowSim: Float = EngineTime.ToFloat(GameInstance.GetSimTime(game));
        let elapsed: Float = spawnedAt > 0.00 ? (nowSim - spawnedAt) : 10.00;
        if elapsed < 4.50 { return false; }
        let des: ref<DynamicEntitySystem> = GameInstance.GetDynamicEntitySystem();
        if !IsDefined(des) || !des.IsManaged(eid) || !des.IsSpawned(eid) { return false; }
        let npc: ref<NPCPuppet> = des.GetEntity(eid) as NPCPuppet;
        if !IsDefined(npc) { return false; }
        return Vector4.Distance(pPos, npc.GetWorldPosition()) <= 4.50;
    }

    private final func SetNpcPassive(eid: EntityID, player: ref<PlayerPuppet>) -> Void {
        let npc: ref<NPCPuppet> = GameInstance.FindEntityByID(this.GetGameInstance(), eid) as NPCPuppet;
        if IsDefined(npc) && IsDefined(player) {
            let oAtt: ref<AttitudeAgent> = npc.GetAttitudeAgent();
            let pAtt: ref<AttitudeAgent> = player.GetAttitudeAgent();
            if IsDefined(oAtt) && IsDefined(pAtt) {
                oAtt.SetAttitudeTowards(pAtt, EAIAttitude.AIA_Neutral);
                pAtt.SetAttitudeTowards(oAtt, EAIAttitude.AIA_Neutral);
            }
        }
    }

    // -----------------------------------------------------------------------
    // Lip-Sync JALI 30 FPS y Gestos Conversacionales
    // -----------------------------------------------------------------------

    private final func MapRickyClipId(evt: CName) -> Int32 {
        if Equals(evt, n"santa_studio_ricky_01") { return 1; }
        if Equals(evt, n"santa_studio_ricky_02") { return 2; }
        if Equals(evt, n"santa_001") { return 3; }
        if Equals(evt, n"santa_002") { return 4; }
        if Equals(evt, n"santa_003") { return 5; }
        if Equals(evt, n"santa_004") { return 6; }
        if Equals(evt, n"santa_005") { return 7; }
        if Equals(evt, n"santa_006") { return 8; }
        if Equals(evt, n"santa_007") { return 9; }
        if Equals(evt, n"santa_008") { return 10; }
        if Equals(evt, n"santa_037") { return 11; }
        return 0;
    }

    private final func MapNicolasClipId(evt: CName) -> Int32 {
        if Equals(evt, n"santa_012") { return 1; }
        if Equals(evt, n"santa_013") { return 2; }
        if Equals(evt, n"santa_014") { return 3; }
        if Equals(evt, n"santa_015") { return 4; }
        if Equals(evt, n"santa_016") { return 5; }
        if Equals(evt, n"santa_017") { return 6; }
        if Equals(evt, n"santa_018") { return 7; }
        if Equals(evt, n"santa_019") { return 8; }
        if Equals(evt, n"santa_020") { return 9; }
        if Equals(evt, n"santa_021") { return 10; }
        if Equals(evt, n"santa_022") { return 11; }
        if Equals(evt, n"santa_023") { return 12; }
        if Equals(evt, n"santa_024") { return 13; }
        return 0;
    }

    private final func MapBarbaraClipId(evt: CName) -> Int32 {
        if Equals(evt, n"santa_025") { return 1; }
        if Equals(evt, n"santa_026") { return 2; }
        if Equals(evt, n"santa_030") { return 3; }
        if Equals(evt, n"santa_031") { return 4; }
        if Equals(evt, n"santa_033") { return 5; }
        if Equals(evt, n"santa_042") { return 6; }
        if Equals(evt, n"santa_053_barb_q1") { return 7; }
        if Equals(evt, n"santa_054_barb_q2") { return 8; }
        if Equals(evt, n"santa_055_barb_go") { return 9; }
        return 0;
    }

    private final func ApplyNpcLipSync(eid: EntityID, slot: Int32, bank: Int32, clip: Int32, weight: Float) -> Void {
        if !EntityID.IsDefined(eid) { return; }
        let npc: ref<NPCPuppet> = GameInstance.FindEntityByID(this.GetGameInstance(), eid) as NPCPuppet;
        if !IsDefined(npc) || npc.IsDead() { return; }
        let feat: ref<AnimFeature_SantaLipSync> = new AnimFeature_SantaLipSync();
        feat.slot = slot;
        feat.bank = bank;
        feat.clip = clip;
        feat.weight = weight;
        AnimationControllerComponent.ApplyFeatureToReplicate(npc, n"SantaLipSync", feat);
    }

    private final func TriggerNpcGesture(eid: EntityID, entryId: Int32, instant: Bool) -> Void {
        if !EntityID.IsDefined(eid) || entryId <= 0 { return; }
        let game: GameInstance = this.GetGameInstance();
        let npc: ref<NPCPuppet> = GameInstance.FindEntityByID(game, eid) as NPCPuppet;
        let ws: ref<WorkspotGameSystem> = GameInstance.GetWorkspotSystem(game);
        if IsDefined(npc) && !npc.IsDead() && IsDefined(ws) && ws.IsActorInWorkspot(npc) {
            ws.SendJumpCommandEnt(npc, entryId, instant);
        }
    }

    public final func OnBodyBeatTick(eid: EntityID, token: Int32, entryId: Int32, instant: Bool) -> Void {
        if token != this.m_bodyBeatToken || !EntityID.IsDefined(eid) { return; }
        this.TriggerNpcGesture(eid, entryId, instant);
    }

    private final func ScheduleBodyBeat(eid: EntityID, delaySec: Float, entryId: Int32, instant: Bool) -> Void {
        let cb: ref<SantaBodyBeatCallback> = new SantaBodyBeatCallback();
        cb.system = this;
        cb.eid = eid;
        cb.token = this.m_bodyBeatToken;
        cb.entryId = entryId;
        cb.instant = instant;
        GameInstance.GetDelaySystem(this.GetGameInstance()).DelayCallback(cb, delaySec, false);
    }

    private final func StartSpeechBodyChoreography(eid: EntityID, gestureCount: Int32, duration: Float) -> Void {
        if !EntityID.IsDefined(eid) || gestureCount <= 0 { return; }
        this.m_bodyBeatToken += 1;
        let cur: Int32 = this.m_bodyGestureCursor;
        this.m_bodyGestureCursor += 1;
        let g1: Int32 = 21 + (cur % gestureCount);
        let g2: Int32 = 21 + ((cur + 2) % gestureCount);
        let g3: Int32 = 21 + ((cur + 4) % gestureCount);
        this.TriggerNpcGesture(eid, g1, true);
        if duration >= 3.40 {
            this.ScheduleBodyBeat(eid, duration * 0.34, g2, true);
        }
        if duration >= 6.20 {
            this.ScheduleBodyBeat(eid, duration * 0.67, g3, true);
        }
    }

    private final func StopActiveLipSync() -> Void {
        this.m_bodyBeatToken += 1;
        if EntityID.IsDefined(this.m_activeLipEntity) {
            this.ApplyNpcLipSync(this.m_activeLipEntity, 0, 1, 1, 0.00);
            this.TriggerNpcGesture(this.m_activeLipEntity, 4, false);
            this.m_activeLipEntity = new EntityID();
        }
    }

    // -----------------------------------------------------------------------
    // Actos II-A, II-B y III — Cajero Filántropo, Lista Buena y Patio del Relé
    // -----------------------------------------------------------------------

    private final func TickAct2Atm(player: ref<PlayerPuppet>, pPos: Vector4) -> Void {
        if !this.m_spawnedSpot4 { return; }
        let dist: Float = Vector4.Distance(pPos, this.m_posAtm);
        let psmBB: ref<IBlackboard> = player.GetPlayerStateMachineBlackboard();
        let isCrouching: Bool = IsDefined(psmBB) && psmBB.GetInt(GetAllBlackboardDefs().PlayerStateMachine.Locomotion) == EnumInt(gamePSMLocomotionStates.Crouch);
        let isScanning: Bool = this.IsPlayerScanning(player);
        if !this.m_atmProvoked {
            let provoked: Bool = (player.IsInCombat() && dist <= 35.00)
                || this.IsEnemyProvoked(this.m_atmScav1Id, this.m_posAtm, this.m_spot4SpawnedAt)
                || this.IsEnemyProvoked(this.m_atmScav2Id, this.m_posAtm, this.m_spot4SpawnedAt)
                || this.IsPlayerStandingInEnemyFace(this.m_atmScav1Id, pPos, this.m_posAtm, isCrouching, isScanning, this.m_spot4SpawnedAt)
                || this.IsPlayerStandingInEnemyFace(this.m_atmScav2Id, pPos, this.m_posAtm, isCrouching, isScanning, this.m_spot4SpawnedAt);
            if provoked {
                this.m_atmProvoked = true;
            }
        }
        this.EnsureEnemyHostile(this.m_atmScav1Id, player, n"scavengers", this.m_atmProvoked);
        this.EnsureEnemyHostile(this.m_atmScav2Id, player, n"scavengers", this.m_atmProvoked);
        if !this.m_atmIntroPlayed && dist <= 24.00 && !this.m_speechActive {
            this.m_atmIntroPlayed = true;
            let seqA: array<ref<SantaSpeechStep>>;
            ArrayPush(seqA, this.MakeStep(n"santa_046_atm_pa", n"pa", 7.2));
            ArrayPush(seqA, this.MakeStep(n"santa_v_atm_intro", n"v", 4.5));
            this.StartSpeechSequence(seqA, 0);
        }
    }

    private final func TickAct2Conf(pPos: Vector4) -> Void {
        if !this.m_spawnedSpot6 { return; }
        let dist: Float = Vector4.Distance(pPos, this.m_posConfKiosk);
        if !this.m_confIntroPlayed && dist <= 22.00 && !this.m_speechActive {
            this.m_confIntroPlayed = true;
            let seqK: array<ref<SantaSpeechStep>>;
            ArrayPush(seqK, this.MakeStep(n"santa_060_conf_pa", n"pa", 7.2));
            ArrayPush(seqK, this.MakeStep(n"santa_061_conf_v", n"v", 6.2));
            ArrayPush(seqK, this.MakeStep(n"santa_062_conf_guide1", n"santa", 8.8));
            this.StartSpeechSequence(seqK, 0);
        }
    }

    private final func TickAct2Carol(pPos: Vector4) -> Void {
        if !this.m_spawnedSpot7 { return; }
        let dist: Float = Vector4.Distance(pPos, this.m_posCarolRep);
        if !this.m_carolIntroPlayed && dist <= 24.00 && !this.m_speechActive {
            this.m_carolIntroPlayed = true;
            let seqL: array<ref<SantaSpeechStep>>;
            ArrayPush(seqL, this.MakeStep(n"santa_068_carol_pa", n"pa", 7.4));
            ArrayPush(seqL, this.MakeStep(n"santa_069_carol_nic", n"nicolas", 7.2));
            this.StartSpeechSequence(seqL, 0);
        }
    }

    private final func TickAct2Repo(player: ref<PlayerPuppet>, pPos: Vector4) -> Void {
        if !this.m_spawnedSpot5 { return; }
        let dist: Float = Vector4.Distance(pPos, this.m_posRepoGift);
        let psmBB: ref<IBlackboard> = player.GetPlayerStateMachineBlackboard();
        let isCrouching: Bool = IsDefined(psmBB) && psmBB.GetInt(GetAllBlackboardDefs().PlayerStateMachine.Locomotion) == EnumInt(gamePSMLocomotionStates.Crouch);
        let isScanning: Bool = this.IsPlayerScanning(player);
        if !this.m_repoProvoked {
            let provoked: Bool = (player.IsInCombat() && dist <= 35.00)
                || this.IsEnemyProvoked(this.m_repoAgent1Id, this.m_posRepoGift, this.m_spot5SpawnedAt)
                || this.IsEnemyProvoked(this.m_repoAgent2Id, this.m_posRepoGift, this.m_spot5SpawnedAt)
                || this.IsPlayerStandingInEnemyFace(this.m_repoAgent1Id, pPos, this.m_posRepoGift, isCrouching, isScanning, this.m_spot5SpawnedAt)
                || this.IsPlayerStandingInEnemyFace(this.m_repoAgent2Id, pPos, this.m_posRepoGift, isCrouching, isScanning, this.m_spot5SpawnedAt);
            if provoked {
                this.m_repoProvoked = true;
            }
        }
        this.EnsureEnemyHostile(this.m_repoAgent1Id, player, n"arasaka", this.m_repoProvoked);
        this.EnsureEnemyHostile(this.m_repoAgent2Id, player, n"arasaka", this.m_repoProvoked);
        if !this.m_repoIntroPlayed && dist <= 24.00 && !this.m_speechActive {
            this.m_repoIntroPlayed = true;
            let seqR: array<ref<SantaSpeechStep>>;
            ArrayPush(seqR, this.MakeStep(n"santa_v_repo_intro", n"v", 5.8));
            this.StartSpeechSequence(seqR, 0);
        }
    }

    private final func TickAct3Relay(player: ref<PlayerPuppet>, pPos: Vector4) -> Void {
        let dist: Float = Vector4.Distance(pPos, this.m_posRelayConsole);
        let psmBB: ref<IBlackboard> = player.GetPlayerStateMachineBlackboard();
        let isCrouching: Bool = IsDefined(psmBB) && psmBB.GetInt(GetAllBlackboardDefs().PlayerStateMachine.Locomotion) == EnumInt(gamePSMLocomotionStates.Crouch);
        let isScanning: Bool = this.IsPlayerScanning(player);
        if this.m_spawnedSpot3 && !this.m_barbaraSurrendered {
            if !this.m_relayProvoked {
                let provoked: Bool = (player.IsInCombat() && dist <= 35.00)
                    || this.IsEnemyProvoked(this.m_guard1Id, this.m_posRelayConsole, this.m_spot3SpawnedAt)
                    || this.IsEnemyProvoked(this.m_guard2Id, this.m_posRelayConsole, this.m_spot3SpawnedAt)
                    || this.IsEnemyProvoked(this.m_guard3Id, this.m_posRelayConsole, this.m_spot3SpawnedAt)
                    || this.IsPlayerStandingInEnemyFace(this.m_guard1Id, pPos, this.m_posRelayConsole, isCrouching, isScanning, this.m_spot3SpawnedAt)
                    || this.IsPlayerStandingInEnemyFace(this.m_guard2Id, pPos, this.m_posRelayConsole, isCrouching, isScanning, this.m_spot3SpawnedAt)
                    || this.IsPlayerStandingInEnemyFace(this.m_guard3Id, pPos, this.m_posRelayConsole, isCrouching, isScanning, this.m_spot3SpawnedAt);
                if provoked {
                    this.m_relayProvoked = true;
                }
            }
            this.EnsureEnemyHostile(this.m_guard1Id, player, n"arasaka", this.m_relayProvoked);
            this.EnsureEnemyHostile(this.m_guard2Id, player, n"arasaka", this.m_relayProvoked);
            this.EnsureEnemyHostile(this.m_guard3Id, player, n"arasaka", this.m_relayProvoked);
        }
        if !this.m_relayIntroPlayed && dist <= 28.00 && !this.m_speechActive {
            this.m_relayIntroPlayed = true;
            let seq: array<ref<SantaSpeechStep>>;
            ArrayPush(seq, this.MakeStep(n"santa_v_relay_intro", n"v", 5.2));
            ArrayPush(seq, this.MakeStep(n"santa_025", n"barbara", 5.8));
            ArrayPush(seq, this.MakeStep(n"santa_026", n"barbara", 4.6));
            this.StartSpeechSequence(seq, 0);
        }

        if !this.m_stealthLinePlayed && dist <= 16.00 && isCrouching && !this.m_speechActive && this.m_relayIntroPlayed {
            this.m_stealthLinePlayed = true;
            let seqS: array<ref<SantaSpeechStep>>;
            ArrayPush(seqS, this.MakeStep(n"santa_027", n"santa", 4.8));
            this.StartSpeechSequence(seqS, 0);
        }

        if !this.m_combatLinePlayed && player.IsInCombat() && dist <= 32.00 && !this.m_speechActive {
            this.m_combatLinePlayed = true;
            let seqC: array<ref<SantaSpeechStep>>;
            ArrayPush(seqC, this.MakeStep(n"santa_028", n"santa", 4.2));
            ArrayPush(seqC, this.MakeStep(n"santa_029", n"nicolas", 4.5));
            ArrayPush(seqC, this.MakeStep(n"santa_030", n"barbara", 5.0));
            this.StartSpeechSequence(seqC, 0);
        }

        if !this.m_barbaraSurrendered && this.m_spawnedSpot3 {
            let allGuardsDown: Bool = this.IsNpcNeutralized(this.m_guard1Id, this.m_posRelayConsole, this.m_spot3SpawnedAt)
                && this.IsNpcNeutralized(this.m_guard2Id, this.m_posRelayConsole, this.m_spot3SpawnedAt)
                && this.IsNpcNeutralized(this.m_guard3Id, this.m_posRelayConsole, this.m_spot3SpawnedAt);
            let bothNodesOff: Bool = this.GetFact(n"santa_node_1") > 0 && this.GetFact(n"santa_node_2") > 0;
            if allGuardsDown || bothNodesOff {
                this.m_barbaraSurrendered = true;
                this.SetNpcPassive(this.m_barbaraId, player);
                this.ActivateStage(45, true);
                this.ShowToast(this.GetLoc(n"santa_hud_barbara_ready", "Alto el fuego: confronta a Bárbara Cat."));
                let seqR: array<ref<SantaSpeechStep>>;
                ArrayPush(seqR, this.MakeStep(n"santa_031", n"barbara", 5.2));
                this.StartSpeechSequence(seqR, 0);
            }
        }
    }

    // -----------------------------------------------------------------------
    // Prompts e Interacciones del Mundo (`Choice1` sin press-arm)
    // -----------------------------------------------------------------------

    private final func ShowWorldInteraction(
        kind: Int32,
        titleKey: CName,
        titleFallback: String,
        actionKey: CName,
        actionFallback: String,
        isTalkIcon: Bool,
        opt forceOverride: Bool
    ) -> Void {
        let game: GameInstance = this.GetGameInstance();
        let nowSim: Float = EngineTime.ToFloat(GameInstance.GetSimTime(game));
        if nowSim < this.m_interactionGuardUntil || this.m_dialogActive || this.m_speechActive {
            this.HideWorldInteraction();
            return;
        }
        let uiBB: ref<IBlackboard> = GameInstance.GetBlackboardSystem(game).Get(GetAllBlackboardDefs().UIInteractions);
        if !IsDefined(uiBB) { return; }
        let hubDef: ref<UIInteractionsDef> = GetAllBlackboardDefs().UIInteractions;
        let existing: InteractionChoiceHubData = FromVariant<InteractionChoiceHubData>(uiBB.GetVariant(hubDef.InteractionChoiceHub));
        if existing.active && !this.IsOurInteractionHubId(existing.id) && !forceOverride {
            this.m_interactionShown = false;
            return;
        }
        if this.m_interactionShown && existing.active && this.IsOurInteractionHubId(existing.id) && this.m_interactionKind == kind {
            return;
        }

        let choice: InteractionChoiceData;
        choice.inputAction = n"Choice1";
        choice.rawInputKey = EInputKey.IK_F;
        choice.isHoldAction = false;
        choice.localizedName = this.GetLoc(actionKey, actionFallback);
        ChoiceTypeWrapper.SetType(choice.type, gameinteractionsChoiceType.QuestImportant);
        let iconRecord: wref<ChoiceCaptionIconPart_Record>;
        if isTalkIcon {
            iconRecord = TweakDBInterface.GetChoiceCaptionIconPartRecord(t"ChoiceCaptionParts.TalkIcon");
        }
        if !IsDefined(iconRecord) {
            iconRecord = TweakDBInterface.GetChoiceCaptionIconPartRecord(t"ChoiceCaptionParts.UseIcon");
        }
        if IsDefined(iconRecord) {
            InteractionChoiceCaption.AddPartFromRecord(choice.captionParts, iconRecord);
        }

        let data: InteractionChoiceHubData;
        data.id = -889901;
        data.active = true;
        data.flags = EVisualizerDefinitionFlags.None;
        data.title = this.GetLoc(titleKey, titleFallback);
        ArrayPush(data.choices, choice);

        let visInfo: VisualizersInfo;
        visInfo.activeVisId = -889901;
        ArrayPush(visInfo.visIds, -889901);

        uiBB.SetVariant(hubDef.InteractionChoiceHub, ToVariant(data), true);
        uiBB.SetVariant(hubDef.VisualizersInfo, ToVariant(visInfo), true);
        this.m_interactionShown = true;
        this.m_interactionKind = kind;
        this.m_interactionShownAt = nowSim;
    }

    public final func HideWorldInteraction() -> Void {
        if !this.m_interactionShown { return; }
        this.m_interactionShown = false;
        this.m_interactionKind = 0;
        let uiBB: ref<IBlackboard> = GameInstance.GetBlackboardSystem(this.GetGameInstance()).Get(GetAllBlackboardDefs().UIInteractions);
        if !IsDefined(uiBB) { return; }
        let hubDef: ref<UIInteractionsDef> = GetAllBlackboardDefs().UIInteractions;
        let existing: InteractionChoiceHubData = FromVariant<InteractionChoiceHubData>(uiBB.GetVariant(hubDef.InteractionChoiceHub));
        if this.IsOurInteractionHubId(existing.id) {
            let empty: InteractionChoiceHubData;
            empty.id = -889901;
            empty.active = false;
            let visInfo: VisualizersInfo;
            visInfo.activeVisId = -1;
            uiBB.SetVariant(hubDef.InteractionChoiceHub, ToVariant(empty), true);
            uiBB.SetVariant(hubDef.VisualizersInfo, ToVariant(visInfo), true);
        }
    }

    private final func UpdateWorldPrompt(stage: Int32, pPos: Vector4) -> Void {
        let nowSim: Float = EngineTime.ToFloat(GameInstance.GetSimTime(this.GetGameInstance()));
        if this.m_speechActive || this.m_dialogActive || nowSim < this.m_interactionGuardUntil {
            this.m_activePromptKind = 0;
            this.HideWorldInteraction();
            return;
        }

        let bestKind: Int32 = 0;
        let bestDist: Float = 3.60;
        let d: Float = 0.0;

        if stage == 10 {
            d = Vector4.Distance(pPos, this.m_posRicky);
            if d < bestDist { bestDist = d; bestKind = 1; }
        } else if stage == 21 && this.GetFact(n"santa_clue_1") == 0 {
            d = Vector4.Distance(pPos, this.m_posClue1Burrito);
            if d < bestDist { bestDist = d; bestKind = 2; }
        } else if stage == 22 && this.GetFact(n"santa_clue_2") == 0 {
            d = Vector4.Distance(pPos, this.m_posClue2Terminal);
            if d < bestDist { bestDist = d; bestKind = 3; }
        } else if stage == 23 && this.GetFact(n"santa_clue_3") == 0 {
            d = Vector4.Distance(pPos, this.m_posClue3Gift);
            if d < bestDist { bestDist = d; bestKind = 4; }
        } else if stage == 30 {
            d = Vector4.Distance(pPos, this.m_posNicolas);
            if d < bestDist { bestDist = d; bestKind = 5; }
        } else if stage == 32 && this.GetFact(n"santa_atm_done") == 0 {
            d = Vector4.Distance(pPos, this.m_posAtm);
            if d < 4.20 && d < bestDist + 0.60 { bestDist = d; bestKind = 9; }
        } else if stage == 33 && this.GetFact(n"santa_conf_done") == 0 {
            if this.GetFact(n"santa_conf_f1") == 0 {
                d = Vector4.Distance(pPos, this.m_posConfFuse1);
                if d < 4.00 && d < bestDist + 0.40 { bestDist = d; bestKind = 12; }
            } else if this.GetFact(n"santa_conf_f2") == 0 {
                d = Vector4.Distance(pPos, this.m_posConfFuse2);
                if d < 4.00 && d < bestDist + 0.40 { bestDist = d; bestKind = 13; }
            } else {
                d = Vector4.Distance(pPos, this.m_posConfKiosk);
                if d < 4.20 && d < bestDist + 0.60 { bestDist = d; bestKind = 14; }
            }
        } else if stage == 34 && this.GetFact(n"santa_carol_done") == 0 {
            if this.GetFact(n"santa_carol_b1") == 0 {
                d = Vector4.Distance(pPos, this.m_posCarolB1);
                if d < 4.00 && d < bestDist + 0.40 { bestDist = d; bestKind = 15; }
            } else if this.GetFact(n"santa_carol_b2") == 0 {
                d = Vector4.Distance(pPos, this.m_posCarolB2);
                if d < 4.00 && d < bestDist + 0.40 { bestDist = d; bestKind = 16; }
            } else {
                d = Vector4.Distance(pPos, this.m_posCarolRep);
                if d < 4.20 && d < bestDist + 0.60 { bestDist = d; bestKind = 17; }
            }
        } else if stage == 35 && this.GetFact(n"santa_repo_done") == 0 {
            d = Vector4.Distance(pPos, this.m_posRepoGift);
            if d < 4.20 && d < bestDist + 0.60 { bestDist = d; bestKind = 10; }
        } else if stage == 40 {
            if this.GetFact(n"santa_node_1") == 0 {
                d = Vector4.Distance(pPos, this.m_posNode1);
                if d < bestDist { bestDist = d; bestKind = 6; }
            }
            if this.GetFact(n"santa_node_2") == 0 {
                d = Vector4.Distance(pPos, this.m_posNode2);
                if d < bestDist { bestDist = d; bestKind = 7; }
            }
        } else if stage == 45 {
            d = Vector4.Distance(pPos, this.m_posBarbara);
            if d < 4.20 && d < bestDist + 0.60 { bestDist = d; bestKind = 11; }
        } else if stage == 50 {
            d = Vector4.Distance(pPos, this.m_posRelayConsole);
            if d < bestDist { bestDist = d; bestKind = 8; }
        }

        this.m_activePromptKind = bestKind;
        if bestKind == 1 {
            this.ShowWorldInteraction(1, n"santa_npc_ricky_name", "Ricky «Chollos» Goya", n"santa_int_talk_ricky", "Hablar con Ricky «Chollos» Goya", true, true);
        } else if bestKind == 2 {
            // forceOverride = true para sobreponerse al botón vanilla "Comprar" de la expendedora
            this.ShowWorldInteraction(2, n"santa_spk_vending", "Máquina de Burritos (KringleOS)", n"santa_int_clue1", "Inspeccionar máquina de burritos poseída", false, true);
        } else if bestKind == 3 {
            this.ShowWorldInteraction(3, n"santa_mp_02b_terminal", "Terminal de la Lista", n"santa_int_clue2", "Leer terminal «Lista de Niños Malos»", false, true);
        } else if bestKind == 4 {
            this.ShowWorldInteraction(4, n"santa_mp_02c_gift", "Paquete motivacional", n"santa_int_clue3", "Abrir paquete de «Regalo Motivacional»", false, true);
        } else if bestKind == 5 {
            this.ShowWorldInteraction(5, n"santa_npc_nicolas_name", "Nicolás Noel / S.A.N.T.A. v2.077", n"santa_int_talk_nicolas", "Hablar con Nicolás Noel (S.A.N.T.A.)", true, true);
        } else if bestKind == 9 {
            this.ShowWorldInteraction(9, n"santa_mp_03b_atm", "Cajero Filántropo", n"santa_int_atm", "Revisar registro del «Cajero Filántropo»", false, true);
        } else if bestKind == 12 {
            this.ShowWorldInteraction(12, n"santa_mp_03b2_conf", "Fusible lateral #1", n"santa_int_conf_fuse", "Desactivar fusible del quiosco", false, true);
        } else if bestKind == 13 {
            this.ShowWorldInteraction(13, n"santa_mp_03b2_conf", "Fusible fiscal #2", n"santa_int_conf_fuse", "Desactivar fusible del quiosco", false, true);
        } else if bestKind == 14 {
            this.ShowWorldInteraction(14, n"santa_mp_03b2_conf", "Quiosco de Confesiones", n"santa_int_conf_kiosk", "Purgar Quiosco de Confesiones", false, true);
        } else if bestKind == 15 {
            this.ShowWorldInteraction(15, n"santa_mp_03b3_carol", "Baliza de rastreo #1", n"santa_int_carol_beacon", "Apagar baliza de rastreo", false, true);
        } else if bestKind == 16 {
            this.ShowWorldInteraction(16, n"santa_mp_03b3_carol", "Baliza de rastreo #2", n"santa_int_carol_beacon", "Apagar baliza de rastreo", false, true);
        } else if bestKind == 17 {
            this.ShowWorldInteraction(17, n"santa_mp_03b3_carol", "Repetidor de Villancicos", n"santa_int_carol_rep", "Silenciar Repetidor de Villancicos", false, true);
        } else if bestKind == 10 {
            this.ShowWorldInteraction(10, n"santa_mp_03c_repo", "Paquete embargado", n"santa_int_repo_gift", "Recuperar paquete embargado", false, true);
        } else if bestKind == 11 {
            this.ShowWorldInteraction(11, n"santa_npc_barbara_name", "Bárbara Cat", n"santa_int_talk_barbara", "Hablar con Bárbara Cat", true, true);
        } else if bestKind == 6 {
            this.ShowWorldInteraction(6, n"santa_mp_04_relay", "Nodo publicitario #1", n"santa_int_sabotage_node", "Desactivar nodo publicitario", false, true);
        } else if bestKind == 7 {
            this.ShowWorldInteraction(7, n"santa_mp_04_relay", "Nodo publicitario #2", n"santa_int_sabotage_node", "Desactivar nodo publicitario", false, true);
        } else if bestKind == 8 {
            this.ShowWorldInteraction(8, n"santa_mp_05_console", "Consola del Relé", n"santa_int_console", "Usar consola del Relé Publicitario", false, true);
        } else {
            this.HideWorldInteraction();
        }
    }

    public final func TryHandleWorldInteractionInput() -> Bool {
        let nowSim: Float = EngineTime.ToFloat(GameInstance.GetSimTime(this.GetGameInstance()));
        if nowSim < this.m_interactionGuardUntil { return false; }
        let kind: Int32 = this.m_activePromptKind;
        if !this.m_interactionShown || kind <= 0 { return false; }
        if (nowSim - this.m_interactionShownAt) < 0.15 { return false; }
        this.m_interactionGuardUntil = nowSim + 0.65;
        this.HideWorldInteraction();

        let game: GameInstance = this.GetGameInstance();
        let ts: ref<TransactionSystem> = GameInstance.GetTransactionSystem(game);
        let player: ref<PlayerPuppet> = GameInstance.GetPlayerSystem(game).GetLocalPlayerMainGameObject() as PlayerPuppet;

        if kind == 1 { // Ricky Goya
            let s1: array<ref<SantaSpeechStep>>;
            ArrayPush(s1, this.MakeStep(n"santa_001", n"ricky", 5.2));
            ArrayPush(s1, this.MakeStep(n"santa_002", n"ricky", 5.0));
            this.StartSpeechSequence(s1, 1);
            return true;
        }
        if kind == 2 { // Pista 1: Máquina de burritos poseída
            this.SetFact(n"santa_clue_1", 1);
            this.StartCarolMusic();
            this.ShowToast(this.GetLoc(n"santa_hud_clue_1", "Pista 1/3: Máquina de burritos revisada."));
            let s2: array<ref<SantaSpeechStep>>;
            ArrayPush(s2, this.MakeStep(n"santa_009", n"vending", 5.8));
            ArrayPush(s2, this.MakeStep(n"santa_010", n"vending", 4.8));
            ArrayPush(s2, this.MakeStep(n"santa_011", n"vending", 5.2));
            ArrayPush(s2, this.MakeStep(n"santa_v_clue1", n"v", 4.5));
            this.StartSpeechSequence(s2, 4);
            return true;
        }
        if kind == 3 { // Pista 2: Terminal Lista de Niños Malos
            this.SetFact(n"santa_clue_2", 1);
            if IsDefined(ts) && IsDefined(player) {
                ts.GiveItemByTDBID(player, t"Items.SantaV2077_Shard_NaughtyList", 1);
            }
            this.ShowToast(this.GetLoc(n"santa_hud_clue_2", "Pista 2/3: Shard «Lista de Niños Malos» recogido."));
            let s3: array<ref<SantaSpeechStep>>;
            ArrayPush(s3, this.MakeStep(n"santa_v_clue2", n"v", 4.5));
            this.StartSpeechSequence(s3, 5);
            return true;
        }
        if kind == 4 { // Pista 3: Paquete regalo / Factura en Do Mayor
            this.SetFact(n"santa_clue_3", 1);
            if IsDefined(ts) && IsDefined(player) {
                ts.GiveItemByTDBID(player, t"Items.SantaV2077_Shard_RentCarol", 1);
            }
            this.ShowToast(this.GetLoc(n"santa_hud_clue_3", "Pista 3/3: Shard «Factura en Do Mayor» recogido."));
            let s4: array<ref<SantaSpeechStep>>;
            ArrayPush(s4, this.MakeStep(n"santa_v_clue3", n"v", 4.8));
            this.StartSpeechSequence(s4, 9);
            return true;
        }
        if kind == 5 { // Nicolás Noel / S.A.N.T.A.
            let s5: array<ref<SantaSpeechStep>>;
            ArrayPush(s5, this.MakeStep(n"santa_012", n"santa", 5.4));
            ArrayPush(s5, this.MakeStep(n"santa_013", n"santa", 6.5));
            ArrayPush(s5, this.MakeStep(n"santa_014", n"nicolas", 6.5));
            ArrayPush(s5, this.MakeStep(n"santa_015", n"nicolas", 5.6));
            this.StartSpeechSequence(s5, 2);
            return true;
        }
        if kind == 9 { // Cajero Filántropo (Acto II-A)
            let allAtmDown: Bool = this.IsNpcNeutralized(this.m_atmScav1Id, this.m_posAtm, this.m_spot4SpawnedAt)
                && this.IsNpcNeutralized(this.m_atmScav2Id, this.m_posAtm, this.m_spot4SpawnedAt);
            if !allAtmDown && IsDefined(player) && player.IsInCombat() {
                this.ShowToast(this.GetLoc(n"santa_hud_clear_first", "Neutraliza a los enemigos primero."));
                return true;
            }
            this.SetFact(n"santa_atm_done", 1);
            this.ShowToast(this.GetLoc(n"santa_hud_atm_done", "Registro del Cajero Filántropo recuperado."));
            let s9: array<ref<SantaSpeechStep>>;
            ArrayPush(s9, this.MakeStep(n"santa_047_atm_v", n"v", 6.5));
            ArrayPush(s9, this.MakeStep(n"santa_048_atm_santa", n"santa", 7.2));
            ArrayPush(s9, this.MakeStep(n"santa_049_atm_nic", n"nicolas", 7.0));
            this.StartSpeechSequence(s9, 12);
            return true;
        }
        if kind == 12 { // Fusible 1 Quiosco de Confesiones
            this.SetFact(n"santa_conf_f1", 1);
            this.ShowToast(this.GetLoc(n"santa_hud_conf_fuse1", "Fusible 1/2 desactivado."));
            SantaAudioBridge.PlaySfx(game, n"santa_sfx_cascabel", IsDefined(player) ? player.GetEntityID() : new EntityID());
            let s12: array<ref<SantaSpeechStep>>;
            ArrayPush(s12, this.MakeStep(n"santa_063_conf_fuse1", n"nicolas", 6.5));
            this.StartSpeechSequence(s12, 0);
            return true;
        }
        if kind == 13 { // Fusible 2 Quiosco de Confesiones
            this.SetFact(n"santa_conf_f2", 1);
            this.ShowToast(this.GetLoc(n"santa_hud_conf_fuse2", "Fusible 2/2 desactivado: ya puedes purgar el quiosco."));
            SantaAudioBridge.PlaySfx(game, n"santa_sfx_cascabel", IsDefined(player) ? player.GetEntityID() : new EntityID());
            let s13: array<ref<SantaSpeechStep>>;
            ArrayPush(s13, this.MakeStep(n"santa_064_conf_fuse2", n"santa", 6.5));
            this.StartSpeechSequence(s13, 0);
            return true;
        }
        if kind == 14 { // Purgar Quiosco de Confesiones
            this.SetFact(n"santa_conf_done", 1);
            this.ShowToast(this.GetLoc(n"santa_hud_conf_done", "Quiosco de Confesiones purgado."));
            let s14: array<ref<SantaSpeechStep>>;
            ArrayPush(s14, this.MakeStep(n"santa_065_conf_v_done", n"v", 5.2));
            ArrayPush(s14, this.MakeStep(n"santa_066_conf_done_santa", n"pa", 5.8));
            ArrayPush(s14, this.MakeStep(n"santa_067_conf_done_nic", n"nicolas", 6.4));
            this.StartSpeechSequence(s14, 16);
            return true;
        }
        if kind == 15 { // Baliza 1 Repetidor de Villancicos
            this.SetFact(n"santa_carol_b1", 1);
            this.ShowToast(this.GetLoc(n"santa_hud_carol_b1", "Baliza 1/2 apagada."));
            SantaAudioBridge.PlaySfx(game, n"santa_sfx_cascabel", IsDefined(player) ? player.GetEntityID() : new EntityID());
            let s15: array<ref<SantaSpeechStep>>;
            ArrayPush(s15, this.MakeStep(n"santa_070_carol_b1", n"nicolas", 7.0));
            this.StartSpeechSequence(s15, 0);
            return true;
        }
        if kind == 16 { // Baliza 2 Repetidor de Villancicos
            this.SetFact(n"santa_carol_b2", 1);
            this.ShowToast(this.GetLoc(n"santa_hud_carol_b2", "Baliza 2/2 apagada: ya puedes silenciar el repetidor."));
            SantaAudioBridge.PlaySfx(game, n"santa_sfx_cascabel", IsDefined(player) ? player.GetEntityID() : new EntityID());
            let s16: array<ref<SantaSpeechStep>>;
            ArrayPush(s16, this.MakeStep(n"santa_071_carol_b2", n"santa", 6.8));
            this.StartSpeechSequence(s16, 0);
            return true;
        }
        if kind == 17 { // Silenciar Repetidor de Villancicos
            this.SetFact(n"santa_carol_done", 1);
            this.StopCarolMusic(true);
            if IsDefined(ts) && IsDefined(player) {
                ts.GiveItemByTDBID(player, t"Items.SantaV2077_Shard_SurvivalManual", 1);
            }
            this.ShowToast(this.GetLoc(n"santa_hud_carol_done", "Repetidor silenciado. Shard «Manual de Supervivencia» recogido."));
            let s17: array<ref<SantaSpeechStep>>;
            ArrayPush(s17, this.MakeStep(n"santa_072_carol_v_done", n"v", 5.2));
            ArrayPush(s17, this.MakeStep(n"santa_073_carol_done_nic", n"nicolas", 7.2));
            ArrayPush(s17, this.MakeStep(n"santa_074_carol_done_santa", n"santa", 6.4));
            ArrayPush(s17, this.MakeStep(n"santa_075_carol_v_go", n"v", 5.0));
            this.StartSpeechSequence(s17, 17);
            return true;
        }
        if kind == 10 { // Paquete embargado / Lista Buena (Acto II-D)
            let allRepoDown: Bool = this.IsNpcNeutralized(this.m_repoAgent1Id, this.m_posRepoGift, this.m_spot5SpawnedAt)
                && this.IsNpcNeutralized(this.m_repoAgent2Id, this.m_posRepoGift, this.m_spot5SpawnedAt);
            if !allRepoDown && IsDefined(player) && player.IsInCombat() {
                this.ShowToast(this.GetLoc(n"santa_hud_clear_first", "Neutraliza a los enemigos primero."));
                return true;
            }
            this.SetFact(n"santa_repo_done", 1);
            if IsDefined(ts) && IsDefined(player) {
                ts.GiveItemByTDBID(player, t"Items.SantaV2077_Shard_LiquidationOrder", 1);
            }
            this.ShowToast(this.GetLoc(n"santa_hud_repo_done", "Shard «Orden de Liquidación Total» recogido."));
            let s10: array<ref<SantaSpeechStep>>;
            ArrayPush(s10, this.MakeStep(n"santa_050_repo_v", n"v", 5.8));
            ArrayPush(s10, this.MakeStep(n"santa_051_repo_nic", n"nicolas", 6.0));
            ArrayPush(s10, this.MakeStep(n"santa_052_repo_santa", n"santa", 6.4));
            this.StartSpeechSequence(s10, 13);
            return true;
        }
        if kind == 11 { // Cara a cara con Bárbara Cat (Stage 45)
            this.RunPostSpeechAction(14);
            return true;
        }
        if kind == 6 || kind == 7 { // Sabotear nodos publicitarios
            if kind == 6 { this.SetFact(n"santa_node_1", 1); } else { this.SetFact(n"santa_node_2", 1); }
            this.ShowToast(this.GetLoc(n"santa_hud_node_off", "Nodo publicitario desactivado."));
            SantaAudioBridge.PlaySfx(game, n"santa_sfx_cascabel", IsDefined(player) ? player.GetEntityID() : new EntityID());
            if this.GetFact(n"santa_node_1") > 0 && this.GetFact(n"santa_node_2") > 0 && this.GetCurrentStage() == 40 {
                this.m_barbaraSurrendered = true;
                this.SetNpcPassive(this.m_barbaraId, player);
                this.ActivateStage(45, true);
                this.ShowToast(this.GetLoc(n"santa_hud_barbara_ready", "Alto el fuego: confronta a Bárbara Cat."));
            }
            return true;
        }
        if kind == 8 { // Consola Central del Relé (Finales)
            let s8: array<ref<SantaSpeechStep>>;
            ArrayPush(s8, this.MakeStep(n"santa_032", n"santa", 5.0));
            ArrayPush(s8, this.MakeStep(n"santa_033", n"barbara", 6.2));
            this.StartSpeechSequence(s8, 3);
            return true;
        }
        return false;
    }

    // -----------------------------------------------------------------------
    // Motor de Voz + JALI Lip-Sync + Gestos + Subtítulos CRUID Propios
    // -----------------------------------------------------------------------

    private final func MakeStep(evt: CName, spk: CName, fbDur: Float) -> ref<SantaSpeechStep> {
        let s: ref<SantaSpeechStep> = new SantaSpeechStep();
        s.eventName = evt;
        s.speakerTag = spk;
        s.fallbackDuration = fbDur;
        return s;
    }

    private final func StartSpeechSequence(steps: array<ref<SantaSpeechStep>>, onDoneAction: Int32) -> Void {
        this.StopSpeech();
        SantaAudioBridge.SyncBackendState(this.GetGameInstance(), false);
        this.m_speechSteps = steps;
        this.m_speechIndex = 0;
        this.m_speechToken += 1;
        this.m_speechOnDoneAction = onDoneAction;
        this.m_speechActive = true;
        this.AdvanceSpeechSequence(this.m_speechToken, 0);
    }

    public final func AdvanceSpeechSequence(token: Int32, idx: Int32) -> Void {
        if token != this.m_speechToken { return; }
        this.StopActiveLipSync();

        if idx >= ArraySize(this.m_speechSteps) {
            let doneAct: Int32 = this.m_speechOnDoneAction;
            this.m_speechActive = false;
            this.m_speechOnDoneAction = 0;
            this.m_speechEvtName = n"None";
            if this.m_holoCallActive {
                this.SetRickyCallSpeaking(false);
            }
            this.HideSubtitle();
            if doneAct != 0 {
                let nowSim: Float = EngineTime.ToFloat(GameInstance.GetSimTime(this.GetGameInstance()));
                this.m_interactionGuardUntil = nowSim + 0.65;
            }
            this.RunPostSpeechAction(doneAct);
            return;
        }

        let game: GameInstance = this.GetGameInstance();
        let player: ref<PlayerPuppet> = GameInstance.GetPlayerSystem(game).GetLocalPlayerMainGameObject() as PlayerPuppet;
        let step: ref<SantaSpeechStep> = this.m_speechSteps[idx];
        this.m_speechIndex = idx;
        this.m_speechEvtName = step.eventName;
        this.m_speechStartedAt = EngineTime.ToFloat(GameInstance.GetSimTime(game));

        let spkEid: EntityID = IsDefined(player) ? player.GetEntityID() : new EntityID();
        let resolvedSpk: CName = n"SantaV2077";
        let dur: Float = SantaAudioBridge.ResolveSpeechDuration(game, step.eventName, step.fallbackDuration);
        if Equals(step.speakerTag, n"v") {
            let isFem: Bool = IsDefined(player) && Equals(player.GetResolvedGenderName(), n"Female");
            resolvedSpk = isFem ? n"V (Fem)" : n"V (Male)";
        } else if Equals(step.speakerTag, n"ricky") {
            resolvedSpk = n"Ricky Goya";
            if EntityID.IsDefined(this.m_rickyId) { spkEid = this.m_rickyId; }
            let rClip: Int32 = this.MapRickyClipId(step.eventName);
            if rClip > 0 && EntityID.IsDefined(this.m_rickyId) {
                this.m_lipSlot = (this.m_lipSlot == 1) ? 2 : 1;
                this.m_activeLipEntity = this.m_rickyId;
                this.ApplyNpcLipSync(this.m_rickyId, this.m_lipSlot, 1, rClip, 1.00);
                this.StartSpeechBodyChoreography(this.m_rickyId, 12, dur);
            }
        } else if Equals(step.speakerTag, n"nicolas") || Equals(step.speakerTag, n"santa") {
            resolvedSpk = n"Nicolas Noel";
            if EntityID.IsDefined(this.m_nicolasId) { spkEid = this.m_nicolasId; }
            let nClip: Int32 = this.MapNicolasClipId(step.eventName);
            if nClip > 0 && EntityID.IsDefined(this.m_nicolasId) {
                this.m_lipSlot = (this.m_lipSlot == 1) ? 2 : 1;
                this.m_activeLipEntity = this.m_nicolasId;
                this.ApplyNpcLipSync(this.m_nicolasId, this.m_lipSlot, 1, nClip, 1.00);
                this.StartSpeechBodyChoreography(this.m_nicolasId, 12, dur);
            }
        } else if Equals(step.speakerTag, n"barbara") {
            resolvedSpk = n"Barbara Cat";
            if EntityID.IsDefined(this.m_barbaraId) { spkEid = this.m_barbaraId; }
            let bClip: Int32 = this.MapBarbaraClipId(step.eventName);
            if bClip > 0 && EntityID.IsDefined(this.m_barbaraId) {
                this.m_lipSlot = (this.m_lipSlot == 1) ? 2 : 1;
                this.m_activeLipEntity = this.m_barbaraId;
                this.ApplyNpcLipSync(this.m_barbaraId, this.m_lipSlot, 1, bClip, 1.00);
                this.StartSpeechBodyChoreography(this.m_barbaraId, 6, dur);
            }
        } else if Equals(step.speakerTag, n"vending") {
            resolvedSpk = n"Burrito Machine";
        } else if Equals(step.speakerTag, n"pa") {
            resolvedSpk = n"Corporate PA";
        }

        if this.m_holoCallActive {
            this.SetRickyCallSpeaking(Equals(step.speakerTag, n"ricky"));
        }
        this.m_speechSpeakerEid = spkEid;
        this.m_speechResolvedSpk = resolvedSpk;
        SantaAudioBridge.PlaySpeech(game, step.eventName, spkEid, resolvedSpk);
        this.ShowSubtitle(step, player, dur);

        let cb: ref<SantaSpeechSeqCallback> = new SantaSpeechSeqCallback();
        cb.system = this;
        cb.token = token;
        cb.nextIndex = idx + 1;
        this.m_speechDelayId = GameInstance.GetDelaySystem(game).DelayCallback(cb, MaxF(0.60, dur + 0.12), false);
    }

    public final func TrySkipSpeech() -> Bool {
        if !this.m_speechActive { return false; }
        let nowSim: Float = EngineTime.ToFloat(GameInstance.GetSimTime(this.GetGameInstance()));
        if nowSim - this.m_speechStartedAt < 0.45 { return false; }
        SantaAudioBridge.StopSpeech(this.GetGameInstance(), this.m_speechEvtName, this.m_speechSpeakerEid, this.m_speechResolvedSpk);
        this.m_interactionGuardUntil = nowSim + 0.55;
        GameInstance.GetDelaySystem(this.GetGameInstance()).CancelCallback(this.m_speechDelayId);
        this.AdvanceSpeechSequence(this.m_speechToken, this.m_speechIndex + 1);
        return true;
    }

    private final func StopSpeech() -> Void {
        let game: GameInstance = this.GetGameInstance();
        GameInstance.GetDelaySystem(game).CancelCallback(this.m_speechDelayId);
        if this.m_speechActive {
            SantaAudioBridge.StopSpeech(game, this.m_speechEvtName, this.m_speechSpeakerEid, this.m_speechResolvedSpk);
        }
        this.StopActiveLipSync();
        this.m_speechActive = false;
        this.m_speechEvtName = n"None";
        this.HideSubtitle();
    }

    private final func ShowSubtitle(step: ref<SantaSpeechStep>, player: ref<PlayerPuppet>, duration: Float) -> Void {
        if !IsDefined(player) { return; }
        let text: String = this.GetLoc(step.eventName, "");
        if Equals(text, "") { return; }
        this.HideSubtitle();
        this.m_subSeq += 1ul;
        this.m_subToken += 1;
        this.m_subActiveCruid = CreateCRUID(8899500000ul + this.m_subSeq);
        this.m_subVisible = true;

        let spkName: String = "S.A.N.T.A. v2.077";
        if Equals(step.speakerTag, n"v") { spkName = this.GetLoc(n"santa_spk_v", "V"); }
        else if Equals(step.speakerTag, n"ricky") { spkName = this.GetLoc(n"santa_spk_ricky", "Ricky «Chollos» Goya"); }
        else if Equals(step.speakerTag, n"nicolas") { spkName = this.GetLoc(n"santa_spk_nicolas", "Nicolás Noel"); }
        else if Equals(step.speakerTag, n"santa") { spkName = this.GetLoc(n"santa_spk_santa", "S.A.N.T.A. v2.077"); }
        else if Equals(step.speakerTag, n"barbara") { spkName = this.GetLoc(n"santa_spk_barbara", "Bárbara Cat"); }
        else if Equals(step.speakerTag, n"vending") { spkName = this.GetLoc(n"santa_spk_vending", "Máquina de Burritos (KringleOS)"); }
        else if Equals(step.speakerTag, n"pa") { spkName = this.GetLoc(n"santa_spk_pa", "Altavoz Corporativo"); }

        let line: scnDialogLineData;
        line.id = this.m_subActiveCruid;
        line.duration = MaxF(1.20, duration);
        line.isPersistent = false;
        line.speaker = player;
        line.speakerName = spkName;
        line.text = text;
        line.type = scnDialogLineType.Regular;

        let lines: array<scnDialogLineData>;
        ArrayPush(lines, line);
        let board: ref<IBlackboard> = GameInstance.GetBlackboardSystem(this.GetGameInstance()).Get(GetAllBlackboardDefs().UIGameData);
        if IsDefined(board) {
            board.SetVariant(GetAllBlackboardDefs().UIGameData.ShowDialogLine, ToVariant(lines), true);
        }
        let cb: ref<SantaSubHideCallback> = new SantaSubHideCallback();
        cb.system = this;
        cb.token = this.m_subToken;
        this.m_subDelayId = GameInstance.GetDelaySystem(this.GetGameInstance()).DelayCallback(cb, MaxF(1.20, duration + 0.10), false);
    }

    public final func HideSubtitleIfToken(token: Int32) -> Void {
        if token == this.m_subToken { this.HideSubtitle(); }
    }

    private final func HideSubtitle() -> Void {
        this.m_subToken += 1;
        if NotEquals(this.m_subDelayId, GetInvalidDelayID()) {
            GameInstance.GetDelaySystem(this.GetGameInstance()).CancelCallback(this.m_subDelayId);
            this.m_subDelayId = GetInvalidDelayID();
        }
        if !this.m_subVisible { return; }
        this.m_subVisible = false;
        let board: ref<IBlackboard> = GameInstance.GetBlackboardSystem(this.GetGameInstance()).Get(GetAllBlackboardDefs().UIGameData);
        if IsDefined(board) {
            let hideIds: array<CRUID>;
            ArrayPush(hideIds, this.m_subActiveCruid);
            board.SetVariant(GetAllBlackboardDefs().UIGameData.HideDialogLine, ToVariant(hideIds), true);
        }
    }

    // -----------------------------------------------------------------------
    // Menús de Diálogo Nativos (hubId negativo + colores azul/amarillo)
    // -----------------------------------------------------------------------

    private final func MakeChoice(caption: String, isQuestYellow: Bool) -> ListChoiceData {
        let c: ListChoiceData;
        c.localizedName = caption;
        if isQuestYellow { ChoiceTypeWrapper.SetType(c.type, gameinteractionsChoiceType.QuestImportant); }
        else { ChoiceTypeWrapper.SetType(c.type, gameinteractionsChoiceType.Selected); }
        return c;
    }

    private final func OpenDialog(title: String, choices: array<ListChoiceData>, optIds: array<Int32>) -> Void {
        let game: GameInstance = this.GetGameInstance();
        let uiBB: ref<IBlackboard> = GameInstance.GetBlackboardSystem(game).Get(GetAllBlackboardDefs().UIInteractions);
        if !IsDefined(uiBB) { return; }
        let hubDef: ref<UIInteractionsDef> = GetAllBlackboardDefs().UIInteractions;
        this.m_dialogHubSeq = (this.m_dialogHubSeq + 1) % 35;
        let hubId: Int32 = -889950 - this.m_dialogHubSeq;
        this.m_dialogCurrentHubId = hubId;

        let hub: ListChoiceHubData;
        hub.id = hubId;
        hub.activityState = EVisualizerActivityState.Active;
        hub.flags = EVisualizerDefinitionFlags.None;
        hub.isPhoneLockActive = false;
        hub.title = title;
        hub.choices = choices;

        let container: DialogChoiceHubs;
        ArrayPush(container.choiceHubs, hub);
        let visInfo: VisualizersInfo;
        visInfo.activeVisId = hubId;
        ArrayPush(visInfo.visIds, hubId);

        this.m_cachedDialogHubs = container;
        this.m_dialogOptionIds = optIds;
        this.m_dialogSelectedIdx = 0;
        this.m_dialogOpenedAt = EngineTime.ToFloat(GameInstance.GetSimTime(game));
        this.m_lastDialogNavAt = 0.00;
        this.m_dialogConfirmArmed = false;
        this.m_dialogActive = true;

        uiBB.SetInt(hubDef.SelectedIndex, -1, false);
        uiBB.SetVariant(hubDef.DialogChoiceHubs, ToVariant(container), true);
        uiBB.SetInt(hubDef.ActiveChoiceHubID, hubId, true);
        uiBB.SetInt(hubDef.SelectedIndex, 0, true);
        uiBB.SetVariant(hubDef.VisualizersInfo, ToVariant(visInfo), true);

        if IsDefined(this.m_dialogWidgetCtrl) {
            this.m_dialogWidgetCtrl.SantaSyncAndReveal(ToVariant(container), hubId, 0);
        }
    }

    private final func EnsureDialogVisible() -> Void {
        if IsDefined(this.m_dialogWidgetCtrl) { this.m_dialogWidgetCtrl.SantaEnsureVisible(); }
    }

    public final func SelectDialogChoiceIndex(idx: Int32) -> Bool {
        let count: Int32 = ArraySize(this.m_dialogOptionIds);
        if !this.m_dialogActive || idx < 0 || idx >= count { return false; }
        this.m_dialogSelectedIdx = idx;
        let game: GameInstance = this.GetGameInstance();
        let uiBB: ref<IBlackboard> = GameInstance.GetBlackboardSystem(game).Get(GetAllBlackboardDefs().UIInteractions);
        if IsDefined(uiBB) {
            uiBB.SetInt(GetAllBlackboardDefs().UIInteractions.SelectedIndex, this.m_dialogSelectedIdx, true);
        }
        if IsDefined(this.m_dialogWidgetCtrl) {
            this.m_dialogWidgetCtrl.OnDialogsSelectIndex(this.m_dialogSelectedIdx);
            this.m_dialogWidgetCtrl.SantaEnsureVisible();
        }
        let player: ref<PlayerPuppet> = GameInstance.GetPlayerSystem(game).GetLocalPlayerMainGameObject() as PlayerPuppet;
        if IsDefined(player) {
            GameObject.PlaySoundEvent(player, n"ui_menu_hover");
        }
        return true;
    }

    public final func NavigateDialog(delta: Int32) -> Bool {
        let count: Int32 = ArraySize(this.m_dialogOptionIds);
        if !this.m_dialogActive || count <= 1 { return false; }
        let now: Float = EngineTime.ToFloat(GameInstance.GetSimTime(this.GetGameInstance()));
        if (now - this.m_lastDialogNavAt) < 0.08 {
            return true;
        }
        this.m_lastDialogNavAt = now;
        let nextIdx: Int32 = (this.m_dialogSelectedIdx + delta + count) % count;
        return this.SelectDialogChoiceIndex(nextIdx);
    }

    public final func OnDialogConfirmPressed() -> Void {
        if !this.m_dialogActive { return; }
        let nowSim: Float = EngineTime.ToFloat(GameInstance.GetSimTime(this.GetGameInstance()));
        if (nowSim - this.m_dialogOpenedAt) >= 0.18 {
            this.m_dialogConfirmArmed = true;
        }
    }

    public final func ConfirmDialogSelection() -> Void {
        if !this.m_dialogActive { return; }
        let nowSim: Float = EngineTime.ToFloat(GameInstance.GetSimTime(this.GetGameInstance()));
        if !this.m_dialogConfirmArmed || (nowSim - this.m_dialogOpenedAt) < 0.18 { return; }
        if this.m_dialogSelectedIdx < 0 || this.m_dialogSelectedIdx >= ArraySize(this.m_dialogOptionIds) { return; }
        this.m_dialogConfirmArmed = false;
        this.m_interactionGuardUntil = nowSim + 0.55;
        let optId: Int32 = this.m_dialogOptionIds[this.m_dialogSelectedIdx];
        this.HideDialog();
        this.HandleDialogOption(optId);
    }

    private final func HideDialog() -> Void {
        this.m_dialogActive = false;
        this.m_dialogConfirmArmed = false;
        this.m_lastDialogNavAt = 0.00;
        let uiBB: ref<IBlackboard> = GameInstance.GetBlackboardSystem(this.GetGameInstance()).Get(GetAllBlackboardDefs().UIInteractions);
        if IsDefined(uiBB) {
            let empty: DialogChoiceHubs;
            uiBB.SetVariant(GetAllBlackboardDefs().UIInteractions.DialogChoiceHubs, ToVariant(empty), true);
            uiBB.SetInt(GetAllBlackboardDefs().UIInteractions.ActiveChoiceHubID, -1, true);
        }
        if IsDefined(this.m_dialogWidgetCtrl) { this.m_dialogWidgetCtrl.SantaForceHide(); }
    }

    private final func RunPostSpeechAction(act: Int32) -> Void {
        if act == 1 {
            let cs: array<ListChoiceData>;
            let ids: array<Int32>;
            ArrayPush(cs, this.MakeChoice(this.GetLoc(n"santa_dlg_h1_q1", "¿Un ciberpsicópata vestido de Papá Noel?"), false)); ArrayPush(ids, 101);
            ArrayPush(cs, this.MakeChoice(this.GetLoc(n"santa_dlg_h1_q2", "¿Qué agencia contrata a un Papá Noel en Night City?"), false)); ArrayPush(ids, 102);
            ArrayPush(cs, this.MakeChoice(this.GetLoc(n"santa_dlg_h1_go", "¿Cuánto pagas y dónde lo encuentro?"), true)); ArrayPush(ids, 103);
            this.OpenDialog(this.GetLoc(n"santa_spk_ricky", "Ricky «Chollos» Goya"), cs, ids);
        } else if act == 2 {
            let cs2: array<ListChoiceData>;
            let ids2: array<Int32>;
            ArrayPush(cs2, this.MakeChoice(this.GetLoc(n"santa_dlg_h2_q1", "¿Así que sois dos personas en la misma cabeza?"), false)); ArrayPush(ids2, 201);
            ArrayPush(cs2, this.MakeChoice(this.GetLoc(n"santa_dlg_h2_q2", "¿Por qué llevas un monóculo Kiroshi con un LED rojo?"), false)); ArrayPush(ids2, 202);
            ArrayPush(cs2, this.MakeChoice(this.GetLoc(n"santa_dlg_h2_go", "Ricky Goya me paga para desconectarte. ¿Cómo te quito ese chip?"), true)); ArrayPush(ids2, 203);
            this.OpenDialog(this.GetLoc(n"santa_npc_nicolas_name", "Nicolás Noel / S.A.N.T.A. v2.077"), cs2, ids2);
        } else if act == 3 {
            let cs3: array<ListChoiceData>;
            let ids3: array<Int32>;
            ArrayPush(cs3, this.MakeChoice(this.GetLoc(n"santa_dlg_h3_end_a", "[Borrar a S.A.N.T.A. y liberar a Nicolás (8.000 €$)]"), true)); ArrayPush(ids3, 301);
            ArrayPush(cs3, this.MakeChoice(this.GetLoc(n"santa_dlg_h3_end_b", "[Separarlos: liberar a Nicolás y mudar a S.A.N.T.A. al quiosco cuatro]"), true)); ArrayPush(ids3, 302);
            ArrayPush(cs3, this.MakeChoice(this.GetLoc(n"santa_dlg_h3_end_c", "[Vender el chip a Bárbara Cat (12.000 €$)]"), true)); ArrayPush(ids3, 303);
            this.OpenDialog(this.GetLoc(n"santa_mp_05_console", "Consola del Relé"), cs3, ids3);
        } else if act == 4 {
            this.ActivateStage(22, true);
        } else if act == 5 {
            this.ActivateStage(23, true);
        } else if act == 9 {
            this.ActivateStage(30, true);
        } else if act == 10 {
            if this.m_holoCallActive { this.EndRickyOpeningVideocall(); }
            this.ActivateStage(10, true);
        } else if act == 12 {
            this.ActivateStage(33, true);
        } else if act == 16 {
            this.ActivateStage(34, true);
        } else if act == 17 {
            this.ActivateStage(35, true);
        } else if act == 13 {
            this.ActivateStage(40, true);
        } else if act == 14 {
            let cs4: array<ListChoiceData>;
            let ids4: array<Int32>;
            ArrayPush(cs4, this.MakeChoice(this.GetLoc(n"santa_dlg_h4_q1", "¿En serio vas a borrar a un actor por regalar un inhalador?"), false)); ArrayPush(ids4, 401);
            ArrayPush(cs4, this.MakeChoice(this.GetLoc(n"santa_dlg_h4_q2", "Ricky Goya cree que solo buscas evitar una demanda de Kiroshi."), false)); ArrayPush(ids4, 402);
            ArrayPush(cs4, this.MakeChoice(this.GetLoc(n"santa_dlg_h4_go", "Se acabó el discurso legal. Apártate de la consola."), true)); ArrayPush(ids4, 403);
            this.OpenDialog(this.GetLoc(n"santa_npc_barbara_name", "Bárbara Cat"), cs4, ids4);
        } else if act == 15 {
            this.ActivateStage(50, true);
            this.ShowToast(this.GetLoc(n"santa_hud_console_open", "Consola del Relé desbloqueada."));
        } else if act == 6 {
            this.GrantMoney(8000);
            this.GiveItemDelayed(t"Items.SantaV2077_Shard_RewardSummary", 1, 0.50);
            this.GiveItemDelayed(t"Items.SantaV2077_CandyCaneSMG", 1, 0.90);
            this.SetFact(n"santa_v2077_arsenal_v110_granted", 1);
            this.ShowToast(this.GetLoc(n"santa_hud_paid_a", "Recibidos 8.000 €$, Bastón de Caramelo. Final A: Desenchufar el Milagro."));
            this.ShowRewardCard(1);
            this.ActivateStage(91, true);
        } else if act == 7 {
            this.GrantMoney(4000);
            this.GiveItemDelayed(t"Items.SantaV2077_Shard_NiceCert", 1, 0.45);
            this.GiveItemDelayed(t"Items.SantaV2077_Shard_RewardSummary", 1, 0.80);
            this.GiveItemDelayed(t"Items.SantaV2077_TacticalCoal", 1, 1.15);
            this.GiveItemDelayed(t"Items.SantaV2077_CandyCaneSMG", 1, 1.45);
            this.GiveItemDelayed(t"Items.SantaV2077_TreeLMG", 1, 1.75);
            this.SetFact(n"santa_v2077_arsenal_v110_granted", 1);
            this.ShowToast(this.GetLoc(n"santa_hud_paid_b", "Recibidos 4.000 €$, Certificado y Arsenal Navideño Completo (3 armas). Final B."));
            this.ShowRewardCard(2);
            this.ActivateStage(92, true);
        } else if act == 8 {
            this.GrantMoney(12000);
            this.GiveItemDelayed(t"Items.SantaV2077_Shard_RewardSummary", 1, 0.50);
            this.GiveItemDelayed(t"Items.SantaV2077_TreeLMG", 1, 0.90);
            this.SetFact(n"santa_v2077_arsenal_v110_granted", 1);
            this.ShowToast(this.GetLoc(n"santa_hud_paid_c", "Recibidos 12.000 €$ y Árbol de Navidad-2077. Final C: Liquidación de Activos."));
            this.ShowRewardCard(3);
            this.ActivateStage(93, true);
        }
    }

    public final func GrantHolidayArsenalv110() -> Void {
        let game: GameInstance = this.GetGameInstance();
        let player: ref<PlayerPuppet> = GetPlayer(game);
        let ts: ref<TransactionSystem> = GameInstance.GetTransactionSystem(game);
        if !IsDefined(player) || !IsDefined(ts) { return; }

        let granted: Int32 = 0;
        let coalID: ItemID = ItemID.FromTDBID(t"Items.SantaV2077_TacticalCoal");
        let caneID: ItemID = ItemID.FromTDBID(t"Items.SantaV2077_CandyCaneSMG");
        let treeID: ItemID = ItemID.FromTDBID(t"Items.SantaV2077_TreeLMG");

        if !ts.HasItem(player, coalID) {
            this.GiveItemDelayed(t"Items.SantaV2077_TacticalCoal", 1, 0.35);
            granted += 1;
        }
        if !ts.HasItem(player, caneID) {
            this.GiveItemDelayed(t"Items.SantaV2077_CandyCaneSMG", 1, 0.70);
            granted += 1;
        }
        if !ts.HasItem(player, treeID) {
            this.GiveItemDelayed(t"Items.SantaV2077_TreeLMG", 1, 1.05);
            granted += 1;
        }

        this.SetFact(n"santa_v2077_arsenal_v110_granted", 1);
        SantaAudioBridge.PlaySfx(game, n"santa_sfx_cascabel", player.GetEntityID());
        if granted > 0 {
            this.ShowToast("¡Arsenal Navideño v1.1.0 entregado! (Carbón Táctico, Bastón de Caramelo, Árbol-2077)");
        } else {
            this.ShowToast("Ya tienes las 3 armas navideñas de S.A.N.T.A. v2.077 en tu inventario.");
        }
    }

    // -----------------------------------------------------------------------
    // Ficha visual HUD de Recompensas (auto-oculta tras 16 s)
    // -----------------------------------------------------------------------

    public final func ShowRewardCard(endingKind: Int32) -> Void {
        let inkSys: ref<inkSystem> = GameInstance.GetInkSystem();
        if !IsDefined(inkSys) { return; }
        let hudLayer: ref<inkLayerWrapper> = inkSys.GetLayer(n"inkHUDLayer");
        if !IsDefined(hudLayer) { return; }
        let hudWin: wref<inkCompoundWidget> = hudLayer.GetVirtualWindow() as inkCompoundWidget;
        if !IsDefined(hudWin) { return; }

        if !IsDefined(this.m_rewardCard) {
            let card: ref<inkCanvas> = new inkCanvas();
            card.SetName(n"SantaRewardCard");
            card.SetAnchor(inkEAnchor.CenterRight);
            card.SetAnchorPoint(new Vector2(1.00, 0.50));
            card.SetMargin(new inkMargin(0.0, 0.0, 68.0, 0.0));
            card.SetSize(840.0, 420.0);
            card.SetVisible(false);

            let rim: ref<inkRectangle> = new inkRectangle();
            rim.SetName(n"SantaRewardRim");
            rim.SetAnchor(inkEAnchor.Fill);
            rim.SetTintColor(new HDRColor(0.95, 0.72, 0.22, 0.92));
            rim.Reparent(card);

            let bg: ref<inkRectangle> = new inkRectangle();
            bg.SetName(n"SantaRewardBg");
            bg.SetAnchor(inkEAnchor.Fill);
            bg.SetMargin(new inkMargin(4.0, 4.0, 4.0, 4.0));
            bg.SetTintColor(new HDRColor(0.035, 0.025, 0.030, 0.94));
            bg.Reparent(card);

            let bar: ref<inkRectangle> = new inkRectangle();
            bar.SetName(n"SantaRewardBar");
            bar.SetAnchor(inkEAnchor.TopFillHorizontaly);
            bar.SetSize(832.0, 10.0);
            bar.SetMargin(new inkMargin(4.0, 4.0, 4.0, 0.0));
            bar.SetTintColor(new HDRColor(0.88, 0.14, 0.16, 0.96));
            bar.Reparent(card);

            let title: ref<inkText> = new inkText();
            title.SetName(n"SantaRewardTitle");
            title.SetFontFamily("base\\gameplay\\gui\\fonts\\raj\\raj.inkfontfamily");
            title.SetFontStyle(n"Bold");
            title.SetFontSize(34);
            title.SetMargin(new inkMargin(32.0, 28.0, 32.0, 0.0));
            title.SetTintColor(new HDRColor(1.00, 0.80, 0.30, 1.00));
            title.Reparent(card);

            let body: ref<inkText> = new inkText();
            body.SetName(n"SantaRewardBody");
            body.SetFontFamily("base\\gameplay\\gui\\fonts\\raj\\raj.inkfontfamily");
            body.SetFontStyle(n"Medium");
            body.SetFontSize(26);
            body.SetMargin(new inkMargin(32.0, 88.0, 32.0, 0.0));
            body.SetTintColor(new HDRColor(0.95, 0.96, 0.98, 1.00));
            body.SetWrapping(true, 760.0, textWrappingPolicy.Default);
            body.Reparent(card);

            let footer: ref<inkText> = new inkText();
            footer.SetName(n"SantaRewardFooter");
            footer.SetFontFamily("base\\gameplay\\gui\\fonts\\raj\\raj.inkfontfamily");
            footer.SetFontStyle(n"Semi-Bold");
            footer.SetFontSize(22);
            footer.SetAnchor(inkEAnchor.BottomLeft);
            footer.SetAnchorPoint(new Vector2(0.00, 1.00));
            footer.SetMargin(new inkMargin(32.0, 0.0, 32.0, 24.0));
            footer.SetTintColor(new HDRColor(0.32, 0.90, 0.98, 0.95));
            footer.Reparent(card);

            card.Reparent(hudWin);
            this.m_rewardCard = card;
            this.m_rewardCardTitle = title;
            this.m_rewardCardBody = body;
            this.m_rewardCardFooter = footer;
        }

        let bodyTxt: String = "";
        if endingKind == 1 {
            bodyTxt = this.GetLoc(n"santa_rew_a_body", "FINAL A: +8.000 €$ | Nicolás libre | Bastón de Caramelo (SMG Icónico).");
        } else if endingKind == 2 {
            bodyTxt = this.GetLoc(n"santa_rew_b_body", "FINAL B: +4.000 €$ | Arsenal Completo: Carbón Táctico + Bastón de Caramelo + Árbol-2077.");
        } else {
            bodyTxt = this.GetLoc(n"santa_rew_c_body", "FINAL C: +12.000 €$ | Chip transferido | Árbol de Navidad-2077 (LMG Icónica).");
        }
        if IsDefined(this.m_rewardCardTitle) {
            this.m_rewardCardTitle.SetText(this.GetLoc(n"santa_rew_title", "RECOMPENSAS — S.A.N.T.A. v2.077"));
        }
        if IsDefined(this.m_rewardCardBody) {
            this.m_rewardCardBody.SetText(bodyTxt);
        }
        if IsDefined(this.m_rewardCardFooter) {
            this.m_rewardCardFooter.SetText(this.GetLoc(n"santa_rew_footer", "Guardado en Diario -> Fragmentos"));
        }
        if IsDefined(this.m_rewardCard) {
            this.m_rewardCard.SetVisible(true);
            this.m_rewardCard.SetOpacity(1.00);
        }
        this.m_rewardCardVisible = true;
        this.m_rewardCardToken += 1;
        let cb: ref<SantaRewardCardHideCallback> = new SantaRewardCardHideCallback();
        cb.system = this;
        cb.token = this.m_rewardCardToken;
        GameInstance.GetDelaySystem(this.GetGameInstance()).DelayCallback(cb, 16.00, false);
    }

    public final func HideRewardCardIfToken(token: Int32) -> Void {
        if token == this.m_rewardCardToken {
            this.HideRewardCard();
        }
    }

    public final func HideRewardCard() -> Void {
        this.m_rewardCardVisible = false;
        this.m_rewardCardToken += 1;
        if IsDefined(this.m_rewardCard) {
            this.m_rewardCard.SetVisible(false);
        }
    }

    private final func HandleDialogOption(optId: Int32) -> Void {
        let seq: array<ref<SantaSpeechStep>>;
        if optId == 101 {
            ArrayPush(seq, this.MakeStep(n"santa_v_h1_q1", n"v", 3.8));
            ArrayPush(seq, this.MakeStep(n"santa_003", n"ricky", 5.2));
            ArrayPush(seq, this.MakeStep(n"santa_004", n"ricky", 6.2));
            this.StartSpeechSequence(seq, 1);
        } else if optId == 102 {
            ArrayPush(seq, this.MakeStep(n"santa_v_h1_q2", n"v", 3.8));
            ArrayPush(seq, this.MakeStep(n"santa_005", n"ricky", 6.2));
            ArrayPush(seq, this.MakeStep(n"santa_006", n"ricky", 4.6));
            this.StartSpeechSequence(seq, 1);
        } else if optId == 103 {
            ArrayPush(seq, this.MakeStep(n"santa_v_h1_go", n"v", 3.8));
            ArrayPush(seq, this.MakeStep(n"santa_007", n"ricky", 5.2));
            ArrayPush(seq, this.MakeStep(n"santa_008", n"ricky", 4.8));
            this.ActivateStage(21, true);
            this.StartSpeechSequence(seq, 0);
        } else if optId == 201 {
            ArrayPush(seq, this.MakeStep(n"santa_v_h2_q1", n"v", 3.8));
            ArrayPush(seq, this.MakeStep(n"santa_016", n"santa", 5.8));
            ArrayPush(seq, this.MakeStep(n"santa_017", n"santa", 5.2));
            ArrayPush(seq, this.MakeStep(n"santa_018", n"nicolas", 4.0));
            this.StartSpeechSequence(seq, 2);
        } else if optId == 202 {
            ArrayPush(seq, this.MakeStep(n"santa_v_h2_q2", n"v", 4.2));
            ArrayPush(seq, this.MakeStep(n"santa_019", n"nicolas", 6.2));
            ArrayPush(seq, this.MakeStep(n"santa_020", n"santa", 5.2));
            this.StartSpeechSequence(seq, 2);
        } else if optId == 203 {
            ArrayPush(seq, this.MakeStep(n"santa_v_h2_go", n"v", 4.6));
            ArrayPush(seq, this.MakeStep(n"santa_021", n"santa", 6.0));
            ArrayPush(seq, this.MakeStep(n"santa_022", n"nicolas", 5.6));
            ArrayPush(seq, this.MakeStep(n"santa_023", n"santa", 5.8));
            ArrayPush(seq, this.MakeStep(n"santa_024", n"nicolas", 5.2));
            this.ActivateStage(32, true);
            this.StartSpeechSequence(seq, 0);
        } else if optId == 401 {
            ArrayPush(seq, this.MakeStep(n"santa_v_h4_q1", n"v", 5.2));
            ArrayPush(seq, this.MakeStep(n"santa_053_barb_q1", n"barbara", 7.8));
            this.StartSpeechSequence(seq, 14);
        } else if optId == 402 {
            ArrayPush(seq, this.MakeStep(n"santa_v_h4_q2", n"v", 4.6));
            ArrayPush(seq, this.MakeStep(n"santa_054_barb_q2", n"barbara", 7.8));
            this.StartSpeechSequence(seq, 14);
        } else if optId == 403 {
            ArrayPush(seq, this.MakeStep(n"santa_v_h4_go", n"v", 4.4));
            ArrayPush(seq, this.MakeStep(n"santa_055_barb_go", n"barbara", 6.2));
            this.StartSpeechSequence(seq, 15);
        } else if optId == 301 {
            ArrayPush(seq, this.MakeStep(n"santa_v_h3_end_a", n"v", 4.8));
            ArrayPush(seq, this.MakeStep(n"santa_034", n"santa", 6.4));
            ArrayPush(seq, this.MakeStep(n"santa_035", n"nicolas", 5.4));
            ArrayPush(seq, this.MakeStep(n"santa_036", n"nicolas", 5.6));
            ArrayPush(seq, this.MakeStep(n"santa_037", n"ricky", 5.0));
            ArrayPush(seq, this.MakeStep(n"santa_056_hope_a", n"nicolas", 8.8));
            this.StartSpeechSequence(seq, 6);
        } else if optId == 302 {
            ArrayPush(seq, this.MakeStep(n"santa_v_h3_end_b", n"v", 4.8));
            ArrayPush(seq, this.MakeStep(n"santa_038", n"santa", 6.2));
            ArrayPush(seq, this.MakeStep(n"santa_039", n"nicolas", 6.0));
            ArrayPush(seq, this.MakeStep(n"santa_040", n"pa", 5.8));
            ArrayPush(seq, this.MakeStep(n"santa_041", n"pa", 5.2));
            ArrayPush(seq, this.MakeStep(n"santa_057_hope_b_santa", n"pa", 8.5));
            ArrayPush(seq, this.MakeStep(n"santa_058_hope_b_nic", n"nicolas", 7.8));
            this.StartSpeechSequence(seq, 7);
        } else if optId == 303 {
            ArrayPush(seq, this.MakeStep(n"santa_v_h3_end_c", n"v", 4.8));
            ArrayPush(seq, this.MakeStep(n"santa_042", n"barbara", 6.4));
            ArrayPush(seq, this.MakeStep(n"santa_043", n"nicolas", 6.4));
            ArrayPush(seq, this.MakeStep(n"santa_044", n"pa", 6.8));
            ArrayPush(seq, this.MakeStep(n"santa_045", n"pa", 2.8));
            ArrayPush(seq, this.MakeStep(n"santa_059_hope_c_pa", n"pa", 9.6));
            this.StartSpeechSequence(seq, 8);
        }
    }

    private final func GrantMoney(amount: Int32) -> Void {
        let game: GameInstance = this.GetGameInstance();
        let player: ref<PlayerPuppet> = GameInstance.GetPlayerSystem(game).GetLocalPlayerMainGameObject() as PlayerPuppet;
        let ts: ref<TransactionSystem> = GameInstance.GetTransactionSystem(game);
        if IsDefined(player) && IsDefined(ts) { ts.GiveItemByTDBID(player, t"Items.money", amount); }
    }

    private final func GiveItemDelayed(tdb: TweakDBID, amount: Int32, delaySec: Float) -> Void {
        let cb: ref<SantaDelayedItemCallback> = new SantaDelayedItemCallback();
        cb.system = this; cb.itemTdb = tdb; cb.amount = amount;
        GameInstance.GetDelaySystem(this.GetGameInstance()).DelayCallback(cb, delaySec, false);
    }

    // -----------------------------------------------------------------------
    // Villancicos cyberpunk de fondo (Máquina de Burritos -> Repetidor)
    // -----------------------------------------------------------------------

    private final func ShouldPlayCarolMusic(stage: Int32) -> Bool {
        if this.m_carolMusicMutedByCet || this.GetFact(n"santa_carol_done") > 0 {
            return false;
        }
        if stage == 21 {
            return this.GetFact(n"santa_clue_1") > 0;
        }
        return stage >= 22 && stage <= 34;
    }

    private final func GetCarolTrackName(idx: Int32) -> CName {
        let m: Int32 = idx % 4;
        if m == 0 { return n"santa_carol_01"; }
        if m == 1 { return n"santa_carol_02"; }
        if m == 2 { return n"santa_carol_03"; }
        return n"santa_carol_04";
    }

    private final func GetCarolTrackFallbackDur(idx: Int32) -> Float {
        let m: Int32 = idx % 4;
        if m == 0 { return 45.00; }
        if m == 1 { return 45.10; }
        if m == 2 { return 45.10; }
        return 45.00;
    }

    private final func StartCarolMusic() -> Void {
        if this.m_carolMusicMutedByCet || this.GetFact(n"santa_carol_done") > 0 {
            return;
        }
        let game: GameInstance = this.GetGameInstance();
        this.m_carolMusicToken += 1;
        if NotEquals(this.m_carolMusicDelayId, GetInvalidDelayID()) {
            GameInstance.GetDelaySystem(game).CancelCallback(this.m_carolMusicDelayId);
            this.m_carolMusicDelayId = GetInvalidDelayID();
        }
        if IsNameValid(this.m_carolMusicCurrentTrack) && NotEquals(this.m_carolMusicCurrentTrack, n"None") {
            SantaAudioBridge.StopMusicTrack(game, this.m_carolMusicCurrentTrack, 0.35);
        }
        let idx: Int32 = this.m_carolMusicIndex % 4;
        let trackName: CName = this.GetCarolTrackName(idx);
        this.m_carolMusicPlaying = true;
        this.m_carolMusicCurrentTrack = trackName;
        SantaAudioBridge.PlayMusicTrack(game, trackName, 0.44, 1.50);
        let dur: Float = SantaAudioBridge.ResolveTrackDuration(game, trackName, this.GetCarolTrackFallbackDur(idx));
        let cb: ref<SantaCarolMusicCallback> = new SantaCarolMusicCallback();
        cb.system = this;
        cb.token = this.m_carolMusicToken;
        this.m_carolMusicDelayId = GameInstance.GetDelaySystem(game).DelayCallback(cb, MaxF(8.00, dur - 0.60), false);
    }

    public final func AdvanceCarolTrack(token: Int32) -> Void {
        if token != this.m_carolMusicToken || !this.m_carolMusicPlaying {
            return;
        }
        if !this.ShouldPlayCarolMusic(this.GetCurrentStage()) {
            this.StopCarolMusic(true);
            return;
        }
        this.m_carolMusicIndex = (this.m_carolMusicIndex + 1) % 4;
        this.StartCarolMusic();
    }

    public final func StopCarolMusic(fadeOut: Bool) -> Void {
        let game: GameInstance = this.GetGameInstance();
        this.m_carolMusicToken += 1;
        if NotEquals(this.m_carolMusicDelayId, GetInvalidDelayID()) {
            GameInstance.GetDelaySystem(game).CancelCallback(this.m_carolMusicDelayId);
            this.m_carolMusicDelayId = GetInvalidDelayID();
        }
        let fadeSec: Float = fadeOut ? 0.90 : 0.00;
        if IsNameValid(this.m_carolMusicCurrentTrack) && NotEquals(this.m_carolMusicCurrentTrack, n"None") {
            SantaAudioBridge.StopMusicTrack(game, this.m_carolMusicCurrentTrack, fadeSec);
        }
        if !fadeOut {
            SantaAudioBridge.StopMusicTrack(game, n"santa_carol_01", 0.00);
            SantaAudioBridge.StopMusicTrack(game, n"santa_carol_02", 0.00);
            SantaAudioBridge.StopMusicTrack(game, n"santa_carol_03", 0.00);
            SantaAudioBridge.StopMusicTrack(game, n"santa_carol_04", 0.00);
        }
        this.m_carolMusicPlaying = false;
        this.m_carolMusicCurrentTrack = n"None";
    }

    public final func ToggleCarolMusicFromCET() -> Bool {
        this.m_carolMusicMutedByCet = !this.m_carolMusicMutedByCet;
        if this.m_carolMusicMutedByCet {
            this.StopCarolMusic(true);
        } else if this.ShouldPlayCarolMusic(this.GetCurrentStage()) {
            this.StartCarolMusic();
        }
        return !this.m_carolMusicMutedByCet;
    }

    public final func NextCarolTrackFromCET() -> Void {
        this.m_carolMusicMutedByCet = false;
        this.m_carolMusicIndex = (this.m_carolMusicIndex + 1) % 4;
        this.StartCarolMusic();
    }
}

// ---------------------------------------------------------------------------
// Hooks de ciclo de vida, Input, Diálogo (`LinearWipe_0`), Lip-Sync y Pines GPS
// ---------------------------------------------------------------------------

@addField(PlayerPuppet)
private let m_santaInputListener: ref<SantaInputListener>;

@addMethod(PlayerPuppet)
public final func EnsureSantaInputListener() -> Void {
    if IsDefined(this.m_santaInputListener) {
        return;
    }
    let actions: array<CName> = [
        n"Choice1",
        n"ChoiceApply",
        n"UI_Apply",
        n"ChoiceScrollUp",
        n"UI_MoveUp",
        n"dpad_up",
        n"UI_DPadUp",
        n"up_button",
        n"navigate_up",
        n"popup_navigate_up",
        n"option_switch_prev",
        n"NextWeapon",
        n"QuickMelee",
        n"UseConsumable",
        n"UseConsumable_Tutorial",
        n"DropCarriedObject",
        n"PickUpBodyFromTakedown",
        n"ChoiceScrollDown",
        n"UI_MoveDown",
        n"dpad_down",
        n"UI_DPadDown",
        n"down_button",
        n"navigate_down",
        n"popup_navigate_down",
        n"option_switch_next",
        n"PreviousWeapon",
        n"IconicCyberware",
        n"CycleObjectives",
        n"CycleTrackedQuestEntry",
        n"mouse_wheel",
        n"Keyboard_1",
        n"Keyboard_2",
        n"Keyboard_3",
        n"Keyboard_4",
        n"WeaponSlot1",
        n"WeaponSlot2",
        n"WeaponSlot3",
        n"WeaponSlot4",
        n"PhoneInteract",
        n"NotificationOpen",
        n"NotificationOpenSMS",
        n"SceneFastForward",
        n"FastForward_Hold"
    ];
    let listener: ref<SantaInputListener> = new SantaInputListener();
    listener.m_player = this;
    this.m_santaInputListener = listener;
    for act in actions {
        this.RegisterInputListener(listener, act);
    }
}

@addMethod(PlayerPuppet)
private final func ClearSantaInputListener() -> Void {
    if IsDefined(this.m_santaInputListener) {
        this.UnregisterInputListener(this.m_santaInputListener);
        this.m_santaInputListener.m_player = null;
        this.m_santaInputListener = null;
    }
}

@wrapMethod(PlayerPuppet)
protected cb func OnGameAttached() -> Bool {
    let res: Bool = wrappedMethod();
    this.EnsureSantaInputListener();
    return res;
}

@wrapMethod(PlayerPuppet)
protected cb func OnMakePlayerVisibleAfterSpawn(evt: ref<EndGracePeriodAfterSpawn>) -> Bool {
    let res: Bool = wrappedMethod(evt);
    this.EnsureSantaInputListener();
    let sys: ref<SantaSystem> = SantaSystem.GetInstance(this.GetGame());
    if IsDefined(sys) { sys.OnPlayerVisible(); }
    return res;
}

@wrapMethod(PlayerPuppet)
protected cb func OnDetach() -> Bool {
    let sys: ref<SantaSystem> = SantaSystem.GetInstance(this.GetGame());
    if IsDefined(sys) {
        sys.SetNcpdSuppressed(false);
        sys.HideRewardCard();
    }
    this.ClearSantaInputListener();
    return wrappedMethod();
}

@wrapMethod(ReactionManagerComponent)
protected cb func OnResetFacialEvent(evt: ref<ResetFacialEvent>) -> Bool {
    let owner: ref<GameObject> = this.GetOwner();
    if IsDefined(owner) {
        let eid: EntityID = owner.GetEntityID();
        let sys: ref<SantaSystem> = SantaSystem.GetInstance(owner.GetGame());
        if IsDefined(sys) && sys.IsActiveLipSyncEntity(eid) { return true; }
        let studio: ref<SantaHolocallStudioSystem> = SantaHolocallStudioSystem.GetInstance(owner.GetGame());
        if IsDefined(studio) && studio.IsStudioLipSyncEntity(eid) { return true; }
    }
    return wrappedMethod(evt);
}

@addMethod(dialogWidgetGameController)
public final func SantaEnsureVisible() -> Void {
    let r: wref<inkWidget> = this.GetRootWidget();
    if IsDefined(r) { r.SetVisible(true); r.SetOpacity(1.00); }
}

@addMethod(dialogWidgetGameController)
public final func SantaSyncAndReveal(data: Variant, hubId: Int32, idx: Int32) -> Void {
    this.OnDialogsData(data);
    this.OnDialogsActivateHub(hubId);
    this.OnDialogsSelectIndex(idx);
    this.SantaEnsureVisible();
}

@addMethod(dialogWidgetGameController)
public final func SantaForceHide() -> Void {
    let empty: DialogChoiceHubs;
    this.OnDialogsData(ToVariant(empty));
    this.OnDialogsActivateHub(-1);
    let r: wref<inkWidget> = this.GetRootWidget();
    if IsDefined(r) { r.SetVisible(false); }
}

@wrapMethod(dialogWidgetGameController)
protected cb func OnInitialize() -> Bool {
    let res: Bool = wrappedMethod();
    let sys: ref<SantaSystem> = SantaSystem.GetInstance(GetGameInstance());
    if IsDefined(sys) { sys.SetDialogWidgetController(this); }
    return res;
}

@wrapMethod(dialogWidgetGameController)
protected cb func OnUninitialize() -> Bool {
    let sys: ref<SantaSystem> = SantaSystem.GetInstance(GetGameInstance());
    if IsDefined(sys) { sys.SetDialogWidgetController(null); }
    return wrappedMethod();
}

@wrapMethod(InteractionUIBase)
protected cb func OnDialogsData(value: Variant) -> Bool {
    if IsDefined(this as dialogWidgetGameController) {
        let sys: ref<SantaSystem> = SantaSystem.GetInstance(GetGameInstance());
        if IsDefined(sys) && sys.IsDialogActive() {
            let incoming: DialogChoiceHubs = FromVariant<DialogChoiceHubs>(value);
            if ArraySize(incoming.choiceHubs) == 0 || !sys.IsOurDialogHubId(incoming.choiceHubs[0].id) {
                (this as dialogWidgetGameController).SantaEnsureVisible();
                return true;
            }
        }
    }
    return wrappedMethod(value);
}

@wrapMethod(dialogWidgetGameController)
protected cb func OnDialogsActivateHub(activeHubId: Int32) -> Bool {
    let sys: ref<SantaSystem> = SantaSystem.GetInstance(GetGameInstance());
    if IsDefined(sys) && sys.IsDialogActive() && !sys.IsOurDialogHubId(activeHubId) {
        this.SantaEnsureVisible();
        return true;
    }
    return wrappedMethod(activeHubId);
}

@wrapMethod(DialogChoiceLogicController)
protected cb func OnInitialize() -> Bool {
    let res: Bool = wrappedMethod();
    if IsDefined(this.m_InActiveTextRoot) {
        this.m_InActiveTextRoot.SetEffectParamValue(inkEffectType.LinearWipe, n"LinearWipe_0", n"transition", 0.00);
    }
    return res;
}

@wrapMethod(DialogChoiceLogicController)
public final func AnimateSelection() -> Void {
    let sys: ref<SantaSystem> = SantaSystem.GetInstance(GetGameInstance());
    let ourDlg: Bool = IsDefined(sys) && sys.IsDialogActive();
    if ourDlg {
        this.m_isPreserveSelectionFadeOut = false;
        let r: wref<inkWidget> = this.GetRootWidget();
        if IsDefined(r) { r.SetVisible(true); r.SetOpacity(1.00); }
    }
    wrappedMethod();
    if ourDlg && Equals(this.m_prevIsSelected, this.m_isSelected) && IsDefined(this.m_InActiveTextRoot) {
        let targetWipe: Float = this.m_isSelected ? 1.00 : 0.00;
        this.m_InActiveTextRoot.SetEffectEnabled(inkEffectType.LinearWipe, n"LinearWipe_0", true);
        this.m_InActiveTextRoot.SetEffectParamValue(inkEffectType.LinearWipe, n"LinearWipe_0", n"transition", targetWipe);
    }
}

@wrapMethod(PhoneSystem)
private final func OnPickupPhone(request: ref<PickupPhoneRequest>) -> Void {
    wrappedMethod(request);
    let sys: ref<SantaSystem> = SantaSystem.GetInstance(this.GetGameInstance());
    if IsDefined(sys) && Equals(request.CallInformation.contactName, n"ricky_goya") {
        sys.OnCustomCallPickedUp(request.CallInformation.contactName, request.shouldBeRejected);
    }
}

// ---------------------------------------------------------------------------
// Video Holocall de Ricky Goya (.bk2 440x440 doble capa hablando / callado)
// ---------------------------------------------------------------------------

@addField(HudPhoneAvatarController)
private let m_santaRickyHoloFeed: wref<inkCanvas>;

@addField(HudPhoneAvatarController)
private let m_santaRickyHoloVideoIdle: wref<inkVideo>;

@addField(HudPhoneAvatarController)
private let m_santaRickyHoloVideoTalk: wref<inkVideo>;

@addField(HudPhoneAvatarController)
private let m_santaRickyHoloTalkAlpha: Float;

@addField(HudPhoneAvatarController)
private let m_santaRickyHoloTargetAlpha: Float;

@addField(HudPhoneAvatarController)
private let m_santaRickyHoloFadeToken: Int32;

@addField(HudPhoneAvatarController)
private let m_santaRickyHoloPlaying: Bool;

@addMethod(HudPhoneAvatarController)
public final func HideSantaRickyHoloFeed(hideRoot: Bool) -> Void {
    this.m_santaRickyHoloFadeToken += 1;
    this.m_santaRickyHoloPlaying = false;
    this.m_santaRickyHoloTalkAlpha = 0.00;
    this.m_santaRickyHoloTargetAlpha = 0.00;
    if IsDefined(this.m_santaRickyHoloVideoTalk) {
        if this.m_santaRickyHoloVideoTalk.IsPlayingVideo() { this.m_santaRickyHoloVideoTalk.Stop(); }
        this.m_santaRickyHoloVideoTalk.SetOpacity(0.00);
        this.m_santaRickyHoloVideoTalk.SetVisible(false);
    }
    if IsDefined(this.m_santaRickyHoloVideoIdle) {
        if this.m_santaRickyHoloVideoIdle.IsPlayingVideo() { this.m_santaRickyHoloVideoIdle.Stop(); }
        this.m_santaRickyHoloVideoIdle.SetOpacity(1.00);
        this.m_santaRickyHoloVideoIdle.SetVisible(false);
    }
    if hideRoot && IsDefined(this.m_santaRickyHoloFeed) {
        this.m_santaRickyHoloFeed.SetVisible(false);
    }
}

@addMethod(HudPhoneAvatarController)
private final func EnsureSantaDualVideoLayersRunning() -> Void {
    if IsDefined(this.m_santaRickyHoloVideoIdle) {
        this.m_santaRickyHoloVideoIdle.SetVisible(true);
        this.m_santaRickyHoloVideoIdle.SetOpacity(1.00);
        if !this.m_santaRickyHoloPlaying || !this.m_santaRickyHoloVideoIdle.IsPlayingVideo() {
            this.m_santaRickyHoloVideoIdle.SetVideoPath(r"santa_v2077\\movies\\santa_ricky_holocall_idle.bk2");
            this.m_santaRickyHoloVideoIdle.SetLoop(true);
            this.m_santaRickyHoloVideoIdle.Play();
        } else if this.m_santaRickyHoloVideoIdle.IsPaused() {
            this.m_santaRickyHoloVideoIdle.Resume();
        }
    }
    if IsDefined(this.m_santaRickyHoloVideoTalk) {
        this.m_santaRickyHoloVideoTalk.SetVisible(true);
        this.m_santaRickyHoloVideoTalk.SetOpacity(this.m_santaRickyHoloTalkAlpha);
        if !this.m_santaRickyHoloPlaying || !this.m_santaRickyHoloVideoTalk.IsPlayingVideo() {
            this.m_santaRickyHoloVideoTalk.SetVideoPath(r"santa_v2077\\movies\\santa_ricky_holocall.bk2");
            this.m_santaRickyHoloVideoTalk.SetLoop(true);
            this.m_santaRickyHoloVideoTalk.Play();
        } else if this.m_santaRickyHoloVideoTalk.IsPaused() {
            this.m_santaRickyHoloVideoTalk.Resume();
        }
    }
    if IsDefined(this.m_santaRickyHoloVideoIdle) && IsDefined(this.m_santaRickyHoloVideoTalk) {
        this.m_santaRickyHoloPlaying = true;
    }
}

@addMethod(HudPhoneAvatarController)
private final func ScheduleSantaHoloFadeTick(token: Int32) -> Void {
    let cb: ref<SantaHoloFadeCallback> = new SantaHoloFadeCallback();
    cb.ctrl = this;
    cb.token = token;
    GameInstance.GetDelaySystem(GetGameInstance()).DelayCallback(cb, 0.03, false);
}

@addMethod(HudPhoneAvatarController)
public final func OnSantaHoloFadeTick(token: Int32) -> Void {
    if token != this.m_santaRickyHoloFadeToken || !this.m_santaRickyHoloPlaying || !IsDefined(this.m_santaRickyHoloVideoTalk) {
        return;
    }
    let diff: Float = this.m_santaRickyHoloTargetAlpha - this.m_santaRickyHoloTalkAlpha;
    if AbsF(diff) <= 0.25 {
        this.m_santaRickyHoloTalkAlpha = this.m_santaRickyHoloTargetAlpha;
        this.m_santaRickyHoloVideoTalk.SetOpacity(this.m_santaRickyHoloTalkAlpha);
        return;
    }
    this.m_santaRickyHoloTalkAlpha += (diff > 0.00 ? 0.25 : -0.25);
    this.m_santaRickyHoloVideoTalk.SetOpacity(this.m_santaRickyHoloTalkAlpha);
    this.ScheduleSantaHoloFadeTick(token);
}

@addMethod(HudPhoneAvatarController)
public final func SetSantaRickyHoloSpeaking(isSpeaking: Bool) -> Void {
    if IsDefined(this.m_santaRickyHoloFeed) { this.m_santaRickyHoloFeed.SetVisible(true); }
    if !IsDefined(this.m_santaRickyHoloVideoIdle) || !IsDefined(this.m_santaRickyHoloVideoTalk) { return; }
    let firstStart: Bool = !this.m_santaRickyHoloPlaying;
    let desiredAlpha: Float = isSpeaking ? 1.00 : 0.00;
    if firstStart {
        this.m_santaRickyHoloTalkAlpha = desiredAlpha;
        this.m_santaRickyHoloTargetAlpha = desiredAlpha;
        this.m_santaRickyHoloVideoTalk.SetOpacity(desiredAlpha);
    }
    this.EnsureSantaDualVideoLayersRunning();
    if !firstStart && AbsF(this.m_santaRickyHoloTargetAlpha - desiredAlpha) > 0.01 {
        this.m_santaRickyHoloTargetAlpha = desiredAlpha;
        this.m_santaRickyHoloFadeToken += 1;
        this.ScheduleSantaHoloFadeTick(this.m_santaRickyHoloFadeToken);
    }
}

@addMethod(HudPhoneAvatarController)
public final func EnsureSantaRickyHoloVisible(isSpeaking: Bool) -> Void {
    if IsDefined(this.m_santaRickyHoloFeed) {
        let desiredAlpha: Float = isSpeaking ? 1.00 : 0.00;
        let needShow: Bool = !this.m_santaRickyHoloFeed.IsVisible() || !this.m_santaRickyHoloPlaying;
        if AbsF(this.m_santaRickyHoloTargetAlpha - desiredAlpha) > 0.01 {
            needShow = true;
        }
        if IsDefined(this.m_santaRickyHoloVideoIdle) && (!this.m_santaRickyHoloVideoIdle.IsVisible() || !this.m_santaRickyHoloVideoIdle.IsPlayingVideo()) {
            needShow = true;
        }
        if IsDefined(this.m_santaRickyHoloVideoTalk) && (!this.m_santaRickyHoloVideoTalk.IsVisible() || !this.m_santaRickyHoloVideoTalk.IsPlayingVideo()) {
            needShow = true;
        }
        if needShow {
            this.m_santaRickyHoloFeed.SetVisible(true);
            this.SetSantaRickyHoloSpeaking(isSpeaking);
        }
    }
}

@wrapMethod(HudPhoneAvatarController)
protected cb func OnStateChanged(widget: wref<inkWidget>, oldState: CName, newState: CName) -> Bool {
    let res: Bool = wrappedMethod(widget, oldState, newState);
    let currentState: EHudPhoneVisibility = this.GetStateFromName(newState);
    if Equals(currentState, EHudPhoneVisibility.Hiding) || Equals(currentState, EHudPhoneVisibility.Invisible) {
        let sys: ref<SantaSystem> = SantaSystem.GetInstance(GetGameInstance());
        if !IsDefined(sys) || !sys.IsRickyVideocallActive() || Equals(currentState, EHudPhoneVisibility.Invisible) {
            this.HideSantaRickyHoloFeed(true);
        }
    }
    return res;
}

@wrapMethod(HudPhoneAvatarController)
private final func RefreshView(avatarID: TweakDBID, const contactName: script_ref<String>, mode: EHudAvatarMode) -> Void {
    wrappedMethod(avatarID, contactName, mode);

    let game: GameInstance = GetGameInstance();
    let sys: ref<SantaSystem> = SantaSystem.GetInstance(game);
    if IsDefined(sys) { sys.RegisterPhoneAvatarController(this); }
    let isRickyContact: Bool = false;
    let bb: ref<IBlackboard> = GameInstance.GetBlackboardSystem(game).Get(GetAllBlackboardDefs().UI_ComDevice);
    if IsDefined(bb) {
        let callInfo: PhoneCallInformation = FromVariant<PhoneCallInformation>(bb.GetVariant(GetAllBlackboardDefs().UI_ComDevice.PhoneCallInformation));
        isRickyContact = Equals(callInfo.contactName, n"ricky_goya") || (!IsNameValid(callInfo.contactName) && IsDefined(sys) && sys.IsRickyVideocallActive());
    } else if IsDefined(sys) && sys.IsRickyVideocallActive() {
        isRickyContact = true;
    }
    let showFeed: Bool = IsDefined(sys) && sys.IsRickyVideocallActive() && isRickyContact && (Equals(mode, EHudAvatarMode.Holocall) || Equals(mode, EHudAvatarMode.Connecting));

    if showFeed {
        inkWidgetRef.SetVisible(this.m_HolocallRenderTexture, false);
        if !IsDefined(this.m_santaRickyHoloFeed) {
            let parent: wref<inkCompoundWidget> = inkWidgetRef.Get(this.m_HolocallHolder) as inkCompoundWidget;
            if !IsDefined(parent) { parent = this.GetRootCompoundWidget(); }
            if IsDefined(parent) {
                let feed: ref<inkCanvas> = new inkCanvas();
                feed.SetName(n"SantaRickyHoloFeed");
                feed.SetHAlign(inkEHorizontalAlign.Left);
                feed.SetVAlign(inkEVerticalAlign.Top);
                feed.SetSize(440.0, 440.0);
                feed.Reparent(parent);

                let bg: ref<inkRectangle> = new inkRectangle();
                bg.SetAnchor(inkEAnchor.Fill);
                bg.SetTintColor(new HDRColor(0.02, 0.05, 0.08, 0.92));
                bg.Reparent(feed);

                let topBar: ref<inkRectangle> = new inkRectangle();
                topBar.SetAnchor(inkEAnchor.TopCenter);
                topBar.SetAnchorPoint(new Vector2(0.50, 0.00));
                topBar.SetMargin(new inkMargin(0.0, 14.0, 0.0, 0.0));
                topBar.SetSize(396.0, 3.0);
                topBar.SetTintColor(new HDRColor(0.18, 0.85, 1.00, 0.90));
                topBar.Reparent(feed);

                let header: ref<inkText> = new inkText();
                header.SetName(n"SantaHoloHeader");
                header.SetFontFamily("base\\gameplay\\gui\\fonts\\raj\\raj.inkfontfamily");
                header.SetFontStyle(n"Semi-Bold");
                header.SetFontSize(19);
                header.SetAnchor(inkEAnchor.TopCenter);
                header.SetAnchorPoint(new Vector2(0.50, 0.00));
                header.SetHorizontalAlignment(textHorizontalAlignment.Center);
                header.SetMargin(new inkMargin(0.0, 22.0, 0.0, 0.0));
                header.SetTintColor(new HDRColor(0.32, 0.94, 1.00, 0.92));
                let holoHdr: String = GetLocalizedTextByKey(n"santa_holo_header");
                if Equals(holoHdr, "") || Equals(holoHdr, "santa_holo_header") {
                    holoHdr = "LÍNEA COMERCIAL // THE GLEN";
                }
                header.SetText(holoHdr);
                header.Reparent(feed);

                let videoIdle: ref<inkVideo> = new inkVideo();
                videoIdle.SetName(n"SantaRickyHoloVideoIdle");
                videoIdle.SetAnchor(inkEAnchor.Centered);
                videoIdle.SetAnchorPoint(new Vector2(0.50, 0.50));
                videoIdle.SetMargin(new inkMargin(0.0, 8.0, 0.0, 0.0));
                videoIdle.SetSize(348.0, 348.0);
                videoIdle.SetTintColor(new HDRColor(1.00, 1.00, 1.00, 1.00));
                videoIdle.SetOpacity(1.00);
                videoIdle.Reparent(feed);

                let videoTalk: ref<inkVideo> = new inkVideo();
                videoTalk.SetName(n"SantaRickyHoloVideoTalk");
                videoTalk.SetAnchor(inkEAnchor.Centered);
                videoTalk.SetAnchorPoint(new Vector2(0.50, 0.50));
                videoTalk.SetMargin(new inkMargin(0.0, 8.0, 0.0, 0.0));
                videoTalk.SetSize(348.0, 348.0);
                videoTalk.SetTintColor(new HDRColor(1.00, 1.00, 1.00, 1.00));
                videoTalk.SetOpacity(0.00);
                videoTalk.Reparent(feed);

                this.m_santaRickyHoloFeed = feed;
                this.m_santaRickyHoloVideoIdle = videoIdle;
                this.m_santaRickyHoloVideoTalk = videoTalk;
                this.m_santaRickyHoloTalkAlpha = 0.00;
                this.m_santaRickyHoloTargetAlpha = 0.00;
                this.m_santaRickyHoloFadeToken = 0;
                this.m_santaRickyHoloPlaying = false;
            }
        }
        if IsDefined(this.m_santaRickyHoloFeed) { this.m_santaRickyHoloFeed.SetVisible(true); }
        if Equals(mode, EHudAvatarMode.Holocall) {
            this.SetSantaRickyHoloSpeaking(sys.IsRickyCurrentlySpeakingInCall());
        } else {
            this.SetSantaRickyHoloSpeaking(false);
        }
    } else {
        this.HideSantaRickyHoloFeed(true);
    }
}

@wrapMethod(QuestMappinController)
protected cb func OnIntro() -> Bool {
    let res: Bool = wrappedMethod();
    let sys: ref<SantaSystem> = SantaSystem.GetInstance(GetGameInstance());
    if IsDefined(sys) && sys.IsSantaJournalMappin(this.m_mappin) {
        let showPin: Bool = sys.IsSantaQuestTrackedInJournal();
        this.SetIgnorePriority(true);
        this.OverrideClamp(true);
        this.SetRootVisible(showPin);
        inkWidgetRef.SetVisible(this.iconWidget, showPin);
        inkWidgetRef.SetOpacity(this.iconWidget, 1.00);
        this.GetRootWidget().SetState(n"Quest");
    }
    return res;
}

@wrapMethod(QuestMappinController)
protected cb func OnUpdate() -> Bool {
    let res: Bool = wrappedMethod();
    let sys: ref<SantaSystem> = SantaSystem.GetInstance(GetGameInstance());
    if IsDefined(sys) && sys.IsSantaJournalMappin(this.m_mappin) {
        let showPin: Bool = sys.IsSantaQuestTrackedInJournal();
        this.SetIgnorePriority(true);
        this.OverrideClamp(true);
        this.SetRootVisible(showPin);
        inkWidgetRef.SetVisible(this.iconWidget, showPin);
        inkWidgetRef.SetOpacity(this.iconWidget, 1.00);
        this.GetRootWidget().SetState(n"Quest");
    }
    return res;
}

@wrapMethod(MinimapQuestMappinController)
protected func Intro() -> Void {
    wrappedMethod();
    let sys: ref<SantaSystem> = SantaSystem.GetInstance(GetGameInstance());
    let m: wref<IMappin> = this.GetMappin();
    if IsDefined(sys) && sys.IsSantaJournalMappin(m) {
        let tr: Bool = sys.IsSantaQuestTrackedInJournal();
        this.OverrideClamp(true);
        this.SetForceHide(!tr);
        this.SetForceShow(tr);
        this.UpdateClamping();
        this.UpdateRootState();
    }
}

@wrapMethod(MinimapQuestMappinController)
protected func Update() -> Void {
    wrappedMethod();
    let sys: ref<SantaSystem> = SantaSystem.GetInstance(GetGameInstance());
    let m: wref<IMappin> = this.GetMappin();
    if IsDefined(sys) && sys.IsSantaJournalMappin(m) {
        let tr: Bool = sys.IsSantaQuestTrackedInJournal();
        this.OverrideClamp(true);
        this.SetForceHide(!tr);
        this.SetForceShow(tr);
        this.UpdateClamping();
        this.UpdateRootState();
    }
}
