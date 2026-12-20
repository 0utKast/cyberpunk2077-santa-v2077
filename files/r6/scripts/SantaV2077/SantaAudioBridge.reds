// S.A.N.T.A. v2.077 — Puente seguro de audio Audioware (invariantes ES/EN + affectedByTimeDilation = false)
module SantaV2077

import Codeware.Localization.*

@if(ModuleExists("Audioware"))
import Audioware.*

public abstract class SantaAudioBridge {
    public static func SyncBackendState(game: GameInstance, fullSync: Bool) -> Void {
        SantaAudioBridge.SyncAudiowareInternal(game, fullSync);
    }

    @if(ModuleExists("Audioware"))
    private static func SyncAudiowareInternal(game: GameInstance, fullSync: Bool) -> Void {
        let awProvider: ref<LocalizationProvider> = GameInstance.GetScriptableSystemsContainer(game).Get(n"Audioware.LocalizationProvider") as LocalizationProvider;
        if IsDefined(awProvider) {
            awProvider.OnLocaleChange();
            awProvider.OnGenderChange();
        }
        if fullSync {
            let volSync: ref<VolumeSettingsListener> = new VolumeSettingsListener();
            volSync.Initialize(game);
            let miscSync: ref<MiscSettingsListener> = new MiscSettingsListener();
            miscSync.Initialize(game);
        }
    }

    @if(!ModuleExists("Audioware"))
    private static func SyncAudiowareInternal(game: GameInstance, fullSync: Bool) -> Void {
    }

    public static func PlaySpeech(game: GameInstance, eventName: CName, speakerEntity: EntityID, resolvedSpeaker: CName) -> Bool {
        return SantaAudioBridge.PlaySpeechInternal(game, eventName, speakerEntity, resolvedSpeaker);
    }

    @if(ModuleExists("Audioware"))
    private static func PlaySpeechInternal(game: GameInstance, eventName: CName, speakerEntity: EntityID, resolvedSpeaker: CName) -> Bool {
        let audioExt: ref<AudioSystemExt> = GameInstance.GetAudioSystemExt(game);
        if !IsDefined(audioExt) {
            return false;
        }
        let settings: ref<AudioSettingsExt> = new AudioSettingsExt();
        settings.affectedByTimeDilation = false;
        audioExt.Play(eventName, speakerEntity, resolvedSpeaker, scnDialogLineType.Invisible, settings);
        return true;
    }

    @if(!ModuleExists("Audioware"))
    private static func PlaySpeechInternal(game: GameInstance, eventName: CName, speakerEntity: EntityID, resolvedSpeaker: CName) -> Bool {
        return false;
    }

    public static func PlaySfx(game: GameInstance, eventName: CName, speakerEntity: EntityID) -> Void {
        SantaAudioBridge.PlaySfxInternal(game, eventName, speakerEntity);
    }

    @if(ModuleExists("Audioware"))
    private static func PlaySfxInternal(game: GameInstance, eventName: CName, speakerEntity: EntityID) -> Void {
        let audioExt: ref<AudioSystemExt> = GameInstance.GetAudioSystemExt(game);
        if IsDefined(audioExt) {
            let settings: ref<AudioSettingsExt> = new AudioSettingsExt();
            settings.affectedByTimeDilation = false;
            audioExt.Play(eventName, speakerEntity, n"None", scnDialogLineType.Invisible, settings);
        }
    }

    @if(!ModuleExists("Audioware"))
    private static func PlaySfxInternal(game: GameInstance, eventName: CName, speakerEntity: EntityID) -> Void {
    }

    public static func ResolveSpeechDuration(game: GameInstance, eventName: CName, fallbackDuration: Float) -> Float {
        let dur: Float = SantaAudioBridge.ResolveDurationInternal(game, eventName);
        if dur > 0.20 {
            return dur;
        }
        return fallbackDuration;
    }

    @if(ModuleExists("Audioware"))
    private static func ResolveDurationInternal(game: GameInstance, eventName: CName) -> Float {
        let audioExt: ref<AudioSystemExt> = GameInstance.GetAudioSystemExt(game);
        if !IsDefined(audioExt) {
            return 0.00;
        }
        let locSys: ref<LocalizationSystem> = LocalizationSystem.GetInstance(game);
        let voiceLocale: LocaleExt = LocaleExt.English;
        let gender: PlayerGender = PlayerGender.Default;
        if IsDefined(locSys) {
            voiceLocale = IntoLocaleExt(locSys.GetVoiceLanguage());
            gender = locSys.GetPlayerGender();
        }
        let dur: Float = audioExt.Duration(eventName, voiceLocale, gender, true);
        if dur <= 0.20 { dur = audioExt.Duration(eventName, voiceLocale, PlayerGender.Default, true); }
        if dur <= 0.20 { dur = audioExt.Duration(eventName, LocaleExt.English, gender, true); }
        if dur <= 0.20 { dur = audioExt.Duration(eventName, LocaleExt.English, PlayerGender.Default, true); }
        if dur <= 0.20 { dur = audioExt.Duration(eventName, LocaleExt.Spanish, gender, true); }
        if dur <= 0.20 { dur = audioExt.Duration(eventName, LocaleExt.Spanish, PlayerGender.Default, true); }
        return dur;
    }

    @if(!ModuleExists("Audioware"))
    private static func ResolveDurationInternal(game: GameInstance, eventName: CName) -> Float {
        return 0.00;
    }

    public static func StopSpeech(game: GameInstance, prevEvt: CName, prevEntity: EntityID, prevSpeaker: CName) -> Void {
        SantaAudioBridge.StopSpeechInternal(game, prevEvt, prevEntity, prevSpeaker);
    }

    @if(ModuleExists("Audioware"))
    private static func StopSpeechInternal(game: GameInstance, prevEvt: CName, prevEntity: EntityID, prevSpeaker: CName) -> Void {
        let audioExt: ref<AudioSystemExt> = GameInstance.GetAudioSystemExt(game);
        if IsDefined(audioExt) && IsNameValid(prevEvt) && NotEquals(prevEvt, n"None") {
            let emptyEid: EntityID;
            audioExt.Stop(prevEvt, prevEntity, prevSpeaker, null);
            audioExt.Stop(prevEvt, prevEntity, n"None", null);
            audioExt.Stop(prevEvt, emptyEid, prevSpeaker, null);
            audioExt.Stop(prevEvt);
        }
    }

    @if(!ModuleExists("Audioware"))
    private static func StopSpeechInternal(game: GameInstance, prevEvt: CName, prevEntity: EntityID, prevSpeaker: CName) -> Void {
    }

    public static func PlayMusicTrack(game: GameInstance, eventName: CName, volume: Float, fadeInSec: Float) -> Bool {
        return SantaAudioBridge.PlayMusicTrackInternal(game, eventName, volume, fadeInSec);
    }

    @if(ModuleExists("Audioware"))
    private static func PlayMusicTrackInternal(game: GameInstance, eventName: CName, volume: Float, fadeInSec: Float) -> Bool {
        let audioExt: ref<AudioSystemExt> = GameInstance.GetAudioSystemExt(game);
        if !IsDefined(audioExt) || !IsNameValid(eventName) || Equals(eventName, n"None") {
            return false;
        }
        let emptyEid: EntityID;
        let settings: ref<AudioSettingsExt> = new AudioSettingsExt();
        settings.loop = false;
        settings.volume = volume;
        settings.affectedByTimeDilation = false;
        if fadeInSec > 0.05 {
            settings.fadeIn = LinearTween.Immediate(fadeInSec);
        }
        audioExt.Play(eventName, emptyEid, n"None", scnDialogLineType.Invisible, settings);
        return true;
    }

    @if(!ModuleExists("Audioware"))
    private static func PlayMusicTrackInternal(game: GameInstance, eventName: CName, volume: Float, fadeInSec: Float) -> Bool {
        return false;
    }

    public static func StopMusicTrack(game: GameInstance, eventName: CName, fadeOutSec: Float) -> Void {
        SantaAudioBridge.StopMusicTrackInternal(game, eventName, fadeOutSec);
    }

    @if(ModuleExists("Audioware"))
    private static func StopMusicTrackInternal(game: GameInstance, eventName: CName, fadeOutSec: Float) -> Void {
        let audioExt: ref<AudioSystemExt> = GameInstance.GetAudioSystemExt(game);
        if IsDefined(audioExt) && IsNameValid(eventName) && NotEquals(eventName, n"None") {
            let emptyEid: EntityID;
            let tween: ref<Tween> = fadeOutSec > 0.05 ? LinearTween.Immediate(fadeOutSec) : null;
            audioExt.Stop(eventName, emptyEid, n"None", tween);
        }
    }

    @if(!ModuleExists("Audioware"))
    private static func StopMusicTrackInternal(game: GameInstance, eventName: CName, fadeOutSec: Float) -> Void {
    }

    public static func ResolveTrackDuration(game: GameInstance, eventName: CName, fallbackDuration: Float) -> Float {
        let dur: Float = SantaAudioBridge.ResolveTrackDurationInternal(game, eventName);
        if dur > 1.00 {
            return dur;
        }
        return fallbackDuration;
    }

    @if(ModuleExists("Audioware"))
    private static func ResolveTrackDurationInternal(game: GameInstance, eventName: CName) -> Float {
        let audioExt: ref<AudioSystemExt> = GameInstance.GetAudioSystemExt(game);
        if !IsDefined(audioExt) || !IsNameValid(eventName) || Equals(eventName, n"None") {
            return 0.00;
        }
        let dur: Float = audioExt.Duration(eventName);
        if dur <= 1.00 {
            dur = audioExt.Duration(eventName, LocaleExt.English, PlayerGender.Default, true);
        }
        return dur;
    }

    @if(!ModuleExists("Audioware"))
    private static func ResolveTrackDurationInternal(game: GameInstance, eventName: CName) -> Float {
        return 0.00;
    }
}
