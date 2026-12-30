#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "FFScript.h"
#include "FFHud.h"
#include "FFStage.generated.h"

class AFFHero; class AFFHerd; class AFFFigure; class AFFTock; class USoundBase; class UAudioComponent; class USoundAttenuation; class UProceduralMeshComponent; class UInstancedStaticMeshComponent; class UStaticMesh; class UStaticMeshComponent; class UPointLightComponent; class USpotLightComponent; class UMaterialInterface; class USceneCaptureComponent2D; class UTextureRenderTarget2D; class UMaterialInstanceDynamic;

namespace FFBook { struct FHand; }
struct FFFPuff { FVector P = FVector::ZeroVector, V = FVector::ZeroVector; FLinearColor C = FLinearColor(.1f, .09f, .08f); float S = 40, Grow = 40, Life = 1, T = 0, A = .6f, G = 0, Glow = 0, Seed = 0, Roll = 0, Spin = 0, Drag = 0; };
struct FFFBit { FVector P, V, W; FQuat Q = FQuat::Identity; float S = 1, T = 0; int32 Kind = 0; bool bRest = false; };
struct FFFTrace { FVector P, D; float L = 0; };
struct FFFGun { double X = 0, Y = 0, Z = 0; float A = 0, S = 1, T = 0, N = 0; bool bOn = false; };
struct FFFoe { AFFFigure* F = nullptr; bool bDead = false, bRuns = false; TFunction<void()> OnHit; };
struct FFFWall { float X0, X1, Z0, Z1, H; }; struct FFFWorks; struct FFFWard; struct FFFBake; struct FFFPress; struct FFFBlot; struct FFFForm; struct FFFHall; struct FFFGold; struct FFFSand; struct FFFPitch; struct FFFOwns; struct FFFScheme; struct FFFMob; struct FFFChamber; struct FFFMopped; struct FFFChart; struct FFFKeys; struct FFFBand; struct FFFQuick; struct FFFDine; struct FFFAnswer; struct FFFBunk; struct FFFWound; struct FFFRise; struct FFFBoard; struct FFFUnder; struct FFFNote; struct FFFTable; struct FFFAbove { FString Who; double Since; FLinearColor Iris, Skin; float Grime; bool bSeen; FString Map; class UTexture* Saw = nullptr; }; // somebody still dying, one floor up

bool FFUntitled(); const TCHAR* FFBodyOf(const FString& Map); const TCHAR* FFAtOf(const FString& Map); const TCHAR* FFJobOf(const FString& Map); const TCHAR* FFHowOf(const FString& Map); // whose body it was, when it stopped, what they did, and what did it
// The one who runs the scene: lines, sounds, prompts, who stands where, what goes off. The script itself is in FFOpening.cpp
UCLASS()
class AFFStage : public AActor
{
	GENERATED_BODY()
public:
	AFFStage();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Why) override;
	virtual void Tick(float Dt) override;

	UPROPERTY() TObjectPtr<AFFHero> Me; UPROPERTY() TObjectPtr<AFFHerd> Ours; UPROPERTY() TObjectPtr<AFFHerd> Theirs; UPROPERTY() TArray<TObjectPtr<AFFFigure>> Cast; UPROPERTY() TArray<TObjectPtr<UObject>> Keep;
	TSharedPtr<FFFWords> W; FFClock C; float T = 0; FRandomStream R{541};

	// words
	FFBeat Say(FString Who, FString Line, float S = 0, AFFFigure* By = nullptr);
	void Call(const TCHAR* Who, const TCHAR* Line, float S = 0, AFFFigure* By = nullptr) { bShout = true; C.Run(Say(Who, Line, S, By)); bShout = false; } static inline bool bShout = false; // (shouted in passing: not said at all when somebody else is talking)
	void Shut(const FString& Who); FFBeat Said(FString Who, float Early = .1f, float Most = 3); // stops somebody in the middle of a word; waits until they have nearly finished
	void Hint(const FString& S, float Sec); void Goal(const FString& A, const FString& B = FString()); void Roll(const FString& S); FFBeat Card(FString K, FString Title, FString Line, float Hold);
	// sound
	void Sfx(const TCHAR* N, float V = 1, float Pan = 0, float At = 0, float Pitch = 1); void Loop(const TCHAR* N, float V); void Hush(const TCHAR* N = nullptr); void Music(const TCHAR* N);
	// people
	AFFFigure* Fig(const TCHAR* Body, double X, double Z, float Ry, const TCHAR* Pose, bool bGun = false, const TCHAR* Name = TEXT(""));
	// things
	UStaticMesh* Thing(const TCHAR* N); UStaticMeshComponent* Put(const TCHAR* N, FVector P = FVector::ZeroVector, FRotator Rot = FRotator::ZeroRotator, float S = 1, USceneComponent* On = nullptr); TArray<AActor*> Tagged(const TCHAR* N); UMaterialInterface* Look(const TCHAR* N);
	// what goes off (smoke is as bright as the place it is in)
	void Puff(const FFFPuff& P) { if (Puffs.Num() >= 1400) return; Puffs.Add(P); if (Gloom) Puffs.Last().C *= Gloom(P.P); } void Smoke(FVector P, float S = 25, float A = .3f, FLinearColor Col = FLinearColor(.22f, .20f, .18f), float Life = 2.4f); void Boom(double X, double Z, float K = 1, bool bBlast = true); void Blood(FVector P, FVector D, int32 N = 14); void Stain(double X, double Z, float Rad, bool bScorch = false); void Bits(FVector P, int32 N, float Up = 5, float Out = 3.4f, bool bMeat = true); void Trace(FVector P, FVector D); void Flash(FVector P, FLinearColor Col, float I, float Rad, float S); void Spill(double X, double Y, double Z, bool bBig = false);
	float Rnd(float A, float B) { return R.FRandRange(A, B); } bool Chance(float P) { return R.FRand() < P; }
	void SetRate(float K);
	int32 Every(TFunction<void(float)> F) { New.Add({++EachId, MoveTemp(F)}); return EachId; } void Stop(int32 Id);
	void After(float S, TFunction<void()> F) { Later.Emplace(S, MoveTemp(F)); }
	FFBeat Over(float S, TFunction<void(float)> F, float First = 0); void Go(float S, TFunction<void(float)> F, float First = 0) { C.Run(Over(S, MoveTemp(F), First)); } // changes something, bit by bit, while the scene carries on
	FFBeat LookOver(FVector At, float S); void Turn(FVector At, float S) { C.Run(LookOver(At, S)); }
	FVector Lens(double X, double Y, double Z) const; // a place in front of your face: right, up, and back towards you
	FFBeat Lids(float To, float S); void Kill(AFFFigure* F, const TCHAR* How); void Hurt(bool bFromGun = true, bool bHard = false);
	double Ground(double X, double Z) const; TFunction<double(double, double)> Land; // the field, unless this is indoors
	void Leave(int32 Back = 0); FFBeat Title(TSharedRef<bool> bGo); void Held(bool b); void ToTitle(); void Restore(); void Only(const FString& Map); static FString Kept(); static bool Reread(int32& Down); static void Jot(int32 Down); static void Discard(); static FString Doing(int32 Down); static void Fallen0(); // the eye there is before anything; stopping; and carrying on tomorrow
	static int32 Round(const TCHAR* Map); static void Order(TArray<FFFAbove>& Dead); // into the next one; how often this place has come round before; and, for a test that begins in the middle, everybody who would have died by now

	friend struct FFFMix; TSharedPtr<struct FFFMix> SoundDesk; // the mixing desk (FFMix.cpp)
	friend FFBeat FFEmil(AFFStage* S); friend struct FFFBrawl; TSharedPtr<struct FFFBrawl> Br; // the fight (FFFight.cpp): who is after whom, and what it has cost you
	// ---- the opening
	FFBeat Opening(); FFBeat Wake(); FFBeat Talk(); FFBeat Shoulder(); FFBeat Tour(); FFBeat RunFirst(); FFBeat RunGuns(); FFBeat Trench(); FFBeat Works(); FFBeat Dud(); FFBeat TheEnd();
	FFBeat Toss(UStaticMeshComponent* O, FVector Start, FString Label); void Hold(int32 Kind); FFFoe* Come(float DX); bool Fire(); void Struck(FFFoe* E);
	void Robot(float Dt); void Snap(const TCHAR* N); void BuildCamp(); void BuildDoor(); void Zip(float H); void HerdStep(AFFHerd& H, float Dt); void FoeStep(AFFHerd& H, float Dt); void Guns(float Dt); void Reap(FFFGun& G); void Follow(float Dt); void Muster(); void OwnBody(float Dt); void BuildGlass(); void Reflect();
	FVector At(double X, double Y, double Z) const; // the tent's own corner of the world

	// ---- the man you shot
	FFBeat Worker(); FFBeat AtBelt(); FFBeat FillOne(int32 I); FFBeat Dock(); FFBeat TeaBreak(); FFBeat LastCrate(); FFBeat Gate(); FFBeat Yard(); void Cut(double X, double Z, float Eye, FVector At, float Fov, bool bSits); FFBeat Writes(UTextureRenderTarget2D* T_, FFBook::FHand H, FVector2D At, int32 From_, int32 To, float Quick, FLinearColor Col, float Thick, float Chalky, bool bRise, TFunction<FVector(const FVector2D&)> Where, UStaticMeshComponent* Stub, FVector Tilts, FVector Off, FVector Fingers, FVector Palm); FFBeat Big(float V); FFBeat Runs(AFFFigure* F, TArray<FVector2D> Way); FFBeat Above(FString Line);
	// ---- the one who tried to save him
	FFBeat Medic(); FFBeat Bucket(); FFBeat TheLeg(); FFBeat TheMetal(); FFBeat OneLeft(); FFBeat TheBoy(); FFBeat Carried(); FFBeat Count(); FFBeat Bread(); void BuildWard(); void Spurt(FVector P, float Away); FFBeat HoldOn(FVector P, FString Label, float Sec, TFunction<void(float, float)> Meanwhile);
	// ---- the one who baked it
	FFBeat Baker(); FFBeat QuarterPast(); FFBeat Yellow(); FFBeat Chit(); FFBeat ThePaper(); FFBeat Hatch(); FFBeat Crush(); FFBeat InThere(); FFBeat Knead(int32 Turns, int32 Kind); FFBeat Bake(int32 N, bool bGold); FFBeat Paces(AFFFigure* F, double X, double Z, float V); FVector Shelf12(); void BuildBook(); void BuildBakery(); TSharedPtr<FFFBake> Oven;
	// ---- the one who wrote it
	FFBeat Writer(); FFBeat TheBucket(); FFBeat ThirdClass(); FFBeat NineLetters(); FFBeat WhatsUnder(); FFBeat PeaceAtSix(); FFBeat TheRest(); FFBeat SextonStreet(); FFBeat Magpie(); FFBeat TheCourt(); FFBeat TheBox(); FFBeat TheDrop(); void InCell(UTextureRenderTarget2D* On); void Hour(int32 H, int32 M_); void BuildPaper(); void BuildNews(); TSharedPtr<FFFPress> Pr;
	// ---- the one it was for
	FFBeat Kin(); FFBeat ThreePages(); FFBeat Trousers(); FFBeat OwnWords(); FFBeat OneBoot(); FFBeat Related(); FFBeat Space(); FFBeat Sign(); FFBeat ForMe(); FFBeat Fill(int32 Page, int32 Of, TFunction<FString(int32)> Ok, TFunction<void()> Do); FFBeat Years(int32 N, const TCHAR* Word, const TCHAR* L, const TCHAR* Who, const TCHAR* Post); void BuildKin(); TSharedPtr<FFFForm> Kn;
	// ---- the one who stamped it
	FFBeat Clerk(); FFBeat Eighty(); FFBeat OneMore(); FFBeat Records(); FFBeat Held(); FFBeat Decide(int32 N, TSharedRef<bool> bRed); void BuildClerk(); TSharedPtr<FFFHall> Hl;
	// ---- the one holding the handle
	FFBeat Evader(); FFBeat TwoBooks(); FFBeat ThisSide(); FFBeat RoadNine(); FFBeat Empty(); void Steers(float Dt); void BuildEvader(); TSharedPtr<FFFGold> Gd;
	// ---- the one who moves them all about
	FFBeat Colonel(); FFBeat FiveThree(); FFBeat HoldIt(); FFBeat TheOne(); FFBeat Compliments(); void BuildTable(); TSharedPtr<FFFSand> Sn;
	// ---- the one who thought of it
	FFBeat Founder(); FFBeat TwentyPast(); FFBeat ShowUs(); FFBeat OnTheGantry(); FFBeat BackABit(); FFBeat AsNew(); void BuildPitch(); TSharedPtr<FFFPitch> Fnd;
	// ---- the one it all belonged to
	FFBeat Owner(); FFBeat FiveToFive(); FFBeat NumberFour(); FFBeat YourWall(); FFBeat Rings(int32 N); void HangUp(); void BuildOwner(); TSharedPtr<FFFOwns> Thr;
	// ---- the one who balanced it
	FFBeat Planner(); FFBeat SevenShort(); FFBeat FromUpHere(); void Disc(int32 R0, int32 I, bool bSand); int32 Peg() const; void Peg(int32 At); void BuildPlan(); TSharedPtr<FFFScheme> Pln;
	// ---- the one they all came to hear
	FFBeat Politician(); FFBeat SayAnything(); FFBeat OnTheBallot(); FFBeat NineOClock(); FFBeat Tells(int32 Nth, TSharedRef<FString> Told); void BuildRally(); TSharedPtr<FFFMob> Mob;
	// ---- the one who wrote the law
	FFBeat Senator(); FFBeat InTheChair(); FFBeat Bell(); FFBeat CarriedOut(); FFBeat Word(int32 I); void Lamps_(); void BuildSenate(); TSharedPtr<FFFChamber> Chm;
	// ---- the one who cleans up
	FFBeat Cleaner(); FFBeat TheFloor(); FFBeat TheValve(); FFBeat TheWindow(); void Scrub(float Dt); FTransform Flake(int32 I) const; bool Somebody(double U, double V) const; void BuildTop(); TSharedPtr<FFFMopped> Swp;
	// ---- the one who counts them
	FFBeat Census(); FFBeat FigOne(); FFBeat ElevenHundred(); void Run_(float Dt); void BuildCount(); TSharedPtr<FFFChart> Cht;
	// ---- the one with half of it
	FFBeat Officer(); FFBeat TenPastFive(); FFBeat Downstairs(); void LampOn(int32 I); void BuildSilo(); TSharedPtr<FFFKeys> Kys;
	// ---- the one with one note
	FFBeat Percussionist(); FFBeat SixtyOne(); FFBeat HouseDown(); void BuildNote(); TSharedPtr<FFFBand> Bnd;
	// ---- seven strangers, one after another
	void Wear(const TCHAR* Body, double X, double Z, float Eye); FFBeat Cut(float Pitch, float Yaw = 0); FFBeat Does(FVector P, const TCHAR* Label, float Sec); FFBeat Next(const TCHAR* Hour, const TCHAR* How, const TCHAR* Who, FLinearColor Iris, FLinearColor Skin); TSharedPtr<FFFQuick> Qk;
	FFBeat LiftMan(); FFBeat Miner(); FFBeat Inspector(); FFBeat Telephonist(); FFBeat BronzeMan(); FFBeat NewKnot(); FFBeat InTheQueue(); void BuildLift(); void BuildMine(); void BuildTrain(); void BuildExchange(); void BuildStatue(); void BuildGallows(); void BuildQueue();
	// ---- a table for two
	FFBeat Supper(); FFBeat YouCame(); FFBeat EyeContact(); FFBeat SmallHours(); FFBeat Dine(FString Who, FString Line, float Mood = -9, float Hold = .9f); FFBeat Answer(TArray<FFFAnswer> L, TSharedRef<int32> Which); void Fonder(int32 N); void BuildDate(); TSharedPtr<FFFDine> Dn;
	// ---- the one at the bottom, who isn't asleep
	FFBeat Magnate(); FFBeat GoodMorning(); FFBeat NotYou(); FFBeat FifteenOfThem(); void LayTheBoard(); void BuildBed(); TSharedPtr<FFFBunk> Bnk;
	// ---- the one in between, whom nobody has ever noticed
	FFBeat Winder(); FFBeat ItWasCold(int32 Tug); FFBeat HisGoodCoat(int32 Tug); void BuildReel(); TSharedPtr<FFFWound> Wnd;
	// ---- the way back up, and the end
	FFBeat Survive(); FFBeat BackUp(); FFBeat AfterHim(); FFBeat AtTheTop(float Sec); FFBeat Outwards(int32 I, float Sec, float Far); FFBeat Inside_(int32 I, float Sec, float Up_); void BuildUp(); FFBeat Finale(); void BuildEnd(); static void Afresh(); TSharedPtr<FFFRise> Rse;
	// ---- the same second again
	FFBeat Spared(AFFFigure* V, UStaticMeshComponent* Ck); FFBeat Regardless(AFFFigure* V, UStaticMeshComponent* Ck); FFBeat Sits(AFFFigure* V); int32 Again = 0; bool bBram = false;
	// ---- and by day, the country they are all in
	FFBeat Country(); void BuildCountry(); void Overhead(float Dt); TSharedPtr<struct FFFCountry> Cn; void Launch(int32 Nation); void Incoming(int32 Nation); FFBeat Burn(int32 Nation, bool bUs, bool bThem); FFBeat Overseer(); // four minutes; and the one who runs it when nobody is watching
	// ---- under all of it, and across from him
	FFBeat Limbo(); void BuildLimbo(); FFBeat Midnight(); void BuildBoard(); FFBeat Setting(); FFBeat Turned(); FFBeat Stare(int32 Mine, int32 Against, TSharedRef<int32> Who); FFBeat Meet(int32 Came, int32 Was, bool bOurs, TSharedRef<int32> Who); FFBeat Glides(int32 Move, bool bOurs); FFBeat Tock(FString Line); void Sheet(bool bMouse); void Pointer(bool bMouse); FFBeat Pick(FFFTable T, TSharedRef<int32> Which); UPROPERTY() TObjectPtr<AFFTock> Ticker; TSharedPtr<FFFBoard> Lg; TSharedPtr<FFFUnder> Ud;
	// ---- the one who took a word out of it
	FFBeat Censor(); FFBeat Elbows(); FFBeat OneGoes(); FFBeat TwoWords(); FFBeat ElevenB(); FFBeat UpTheTube(); FFBeat ItsTrousers(); FFBeat TwoFlaps(); FFBeat HisCall(); FFBeat AllBars(); FFBeat LeanTo(const TCHAR* To, float S); FFBeat Dips(bool bByHand); FFBeat LayBar(FString Label, float Rest, TFunction<bool()> bAnd); FFBeat Copies(FString Word); void Rings(bool bUp); void AtDesk(const TCHAR* Clock, const TCHAR* Date, const TCHAR* Rule_); void BuildCensor(); TSharedPtr<FFFBlot> Bl;
	FFBeat Dive(float Held = 5.2f); void Under(bool bOn); void Remember(const TCHAR* Who, FLinearColor Iris, FLinearColor Skin, float Grime); TArray<FString> StillUp() const; static TArray<FFFAbove>& Upstairs(); static TMap<FName, FString>& Past(); // the way from one life to the next
	void BuildWorks(); void Machines(float Dt); void Dust(int32 N, float Out = 280); void Drops(FVector P, int32 N, FLinearColor Col = FLinearColor(.30f, .33f, .34f)); void Bandage(AFFFigure* F); class UDecalComponent* Wound(AFFFigure* F, const TCHAR* On, FVector At, FVector Into, float Rad); void Stump(AFFFigure* F, const TCHAR* Gone, const TCHAR* Left); void Pinch(int32 Side, FVector At, FVector Fingers, FVector Palm, float Gap, FVector From, float Thin, FVector Off); void Grip(int32 Side, FVector P, FVector Fingers, FVector Palm, float Curl = .5f, bool bLens = true, float Rate = 14, bool bAside = false); void Ungrip(int32 Side = -1); UMaterialInstanceDynamic* Mist() const;
	bool bSkipNow = false; // nobody has to sit through anything: Space, while it is not your turn, takes you to where it is
	float From = 1000; // where a test begins, in metres of the way there
	TArray<FString> Try; int32 Tried = -1; // one setting, tried at several strengths in one play
	TFunction<float(const FVector&)> Gloom; // how much light there is, for things that cannot tell

private:
	bool bSkips = false, bSkipOn = false, bTitle = false; float SkipT = 0, LockT = 0; int32 SkipN = 0; FString SkipG; int32 Skips(float Now); bool Turned_();
	struct FVoice { TWeakObjectPtr<UAudioComponent> A; FString N; float End = 0; }; TMap<FString, FVoice> Voices; // who is speaking, and until when
	struct FEach { int32 Id; TFunction<void(float)> F; }; TArray<FEach> Each, New; TArray<int32> Gone; int32 EachId = 0, LineId = 0; TSharedPtr<SWidget> Hud; TArray<TPair<float, TFunction<void()>>> Later;
	UPROPERTY() TMap<FName, TObjectPtr<USoundBase>> Heard; UPROPERTY() TMap<FName, TObjectPtr<UAudioComponent>> Loops; UPROPERTY() TObjectPtr<UAudioComponent> Band; UPROPERTY() TObjectPtr<USoundAttenuation> Beside; FName BandName; USoundBase* Sound(const FString& N);
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> PuffM; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> TraceM; UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> BitM; UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Lamps; TArray<float> LampT, LampS, LampI; int32 NextLamp = 0; TArray<FFFPuff> Puffs; TArray<FFFBit> Bitten; TArray<FFFTrace> Traces; void TickBits(float Dt); int32 Stains = 0;
	UPROPERTY() TObjectPtr<USceneCaptureComponent2D> Glass; UPROPERTY() TObjectPtr<UTextureRenderTarget2D> GlassT; UPROPERTY() TObjectPtr<UProceduralMeshComponent> Pane; AFFFigure* Twin = nullptr; FVector GlassAt = FVector::ZeroVector; FVector2D GlassS = FVector2D(24, 26); FQuat GlassQ = FQuat::Identity; // where the mirror is, how big, and which way it looks
	TSharedPtr<FFFWorks> Wk; TSharedPtr<FFFWard> Wd; UPROPERTY() TObjectPtr<UStaticMeshComponent> Chalk; bool bHid = true, bDead = false;
	UPROPERTY() TObjectPtr<UProceduralMeshComponent> Door; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Teeth; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Slide; UPROPERTY() TObjectPtr<UStaticMesh> Rifle;
	// the scene's own memory
	TArray<AFFFigure*> Sq, Pool, Posts, Gunners; UPROPERTY() TObjectPtr<UPointLightComponent> Bulb; UPROPERTY() TObjectPtr<USpotLightComponent> Hole; UPROPERTY() TObjectPtr<UStaticMeshComponent> BulbM; void Inside(bool bLit); AFFFigure* Self = nullptr; AFFFigure* Arms = nullptr; TArray<FVector2D> Route; FString Album; float Shutter = 0, ShutterT = 0, RobotT = 0; int32 Frames = 0; float Film = 0, Pulse = 0, Cost = 0, Fine = 58, FineT = 0; bool bTune = false; int32 FineN = 0; int32 Beats = 0; TArray<FString> Tape; FILE* Reel = nullptr; void Note(const TCHAR* Kind, const FString& N, float V = 1, float Pan = 0, float Pitch = 1); TArray<TUniquePtr<FFFoe>> Foes; TArray<FFFGun> Mg; TFunction<void()> Trig; float ZipH = 0, ZipS = 0, Cool = 0, Stag = 0, WideAim = 0, BangT = 1; int32 ZipC = 0, Rounds = 99, Shots = 0, Hits = 0, Hurts = 0, Want = 0; bool bStuck = false, bZipped = false, bBlown = false, bOut = false, bMeet = false, bGuns = false, bShelling = false, bCharge = false, bArmed = false, bTalked = false, bLying = true; int32 Going = 0; /* 0 the camp, 1 down in our trench, 2 the whistle has gone, 3 over the top */ float Push = 1, Bump = 0, Busy = 0, Pant = 0; UPROPERTY() TObjectPtr<UStaticMeshComponent> Wood; UPROPERTY() TObjectPtr<UStaticMeshComponent> Pistol; UPROPERTY() TObjectPtr<UStaticMeshComponent> Daisy; UPROPERTY() TObjectPtr<UStaticMeshComponent> Bolt; UPROPERTY() TObjectPtr<UStaticMeshComponent> Flame; UPROPERTY() TObjectPtr<UPointLightComponent> Lamp; int32 Petals = 0; FString Name = TEXT("Ansel Halloran"), Last = TEXT("Halloran");
};
