// And back up: out through every eye, the right way round, with about a second in each of them. Then the end
#include "FFStage.h"
#include "FFCountry.h"
#include "FFFigure.h"
#include "FFHero.h"
#include "FFHud.h"
#include "FFMix.h"
#include "FFTalk.h"
#include "FFTock.h"
#include "Components/PointLightComponent.h"
#include "Camera/CameraComponent.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Texture2D.h"
#include "ImageUtils.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineModule.h"
#include "RendererInterface.h"
#include "Rendering/NaniteResources.h"
#include "RenderingThread.h"
#include "StaticMeshResources.h"
#include "Misc/Paths.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SDPIScaler.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

UTexture2D* FFPicture(const FString& File, bool bSkin); FString FFStillAt(const FString& N); // FFKeep.cpp
struct FFFRise { TMap<FString, UTexture2D*> Asks; UMaterialInstanceDynamic* Still = nullptr; float K = 0; int32 N = 0, All = 0; TSharedPtr<SWidget> Own; float Card = 0, CardWant = 0, Slide = 0; bool bRoll = false; FString Text; };
struct FMercy { const TCHAR *Map, *Ask, *Other, *Then, *Same, *Else; };
static const TArray<FMercy>& Mercies()
{
	static const TArray<FMercy> L = {
		{TEXT("Top"), TEXT("Nineteen minutes to eight. Your hand’s still on the valve."), TEXT("Open it a crack"), TEXT("Somewhere under the floor, two people breathe in."), TEXT("Leave it"), TEXT("It was on the list.")},
		{TEXT("Silo"), TEXT("“Three.” The key’s gone stiff."), TEXT("Let go of it"), TEXT("It’ll be eight to one. It was always going to be eight to one. You let go."), TEXT("Turn it"), TEXT("It’s in the book.")},
		{TEXT("Plan"), TEXT("One peg left. Your hand’s in the bucket."), TEXT("Leave the hole"), TEXT("Somebody will notice the hole. That’s what a hole’s for."), TEXT("Fill it"), TEXT("Nobody will stand on it anyway.")},
		{TEXT("Note"), TEXT("One bar left. Everybody’s looking at you. You could just not."), TEXT("Don’t"), TEXT("It goes on being quiet. After a bit, nine thousand people hear the rain."), TEXT("Play it"), TEXT("It’s the only one you’ve got.")},
		{TEXT("Rally"), TEXT("It’s live. They want to know whose fault it is."), TEXT("“Mine.”"), TEXT("Nine thousand people don’t know what to do with that. After a bit, they go home."), TEXT("Say it again"), TEXT("They know the way.")},
		{TEXT("Senate"), TEXT("One sentence, and the ink’s still wet."), TEXT("Cross it out"), TEXT("It was a good sentence. Nobody will ever know."), TEXT("Leave it in"), TEXT("It’s a good law.")},
		{TEXT("Office"), TEXT("Somebody on the telephone wants forty."), TEXT("Pay it"), TEXT("It’s a rail. It’s yellow. It’s quite a nice one."), TEXT("₥40 is ₥40"), TEXT("You have them put a sign up.")},
		{TEXT("Pitch"), TEXT("The box is open on your desk. You haven’t signed the card."), TEXT("Keep the sample"), TEXT("You put it in a drawer, and it hums at you."), TEXT("With compliments"), TEXT("He’ll want to lean over it.")},
		{TEXT("Table"), TEXT("There’s something on Road Nine with its lights on."), TEXT("“Then the map’s wrong.”"), TEXT("Nobody’s ever said that in here before. Somebody writes it down."), TEXT("Shell it"), TEXT("It’s not there.")},
		{TEXT("Count"), TEXT("It’s dark on Road Nine. You think there’s one."), TEXT("Put one"), TEXT("There’s a one on it now. They have to go round him."), TEXT("Put none"), TEXT("To the nearest hundred, there’s nobody.")},
		{TEXT("Road"), TEXT("The handle’s warm, and somebody’s still knocking."), TEXT("Shout “stand back”"), TEXT("He stands back. He’s very good at doing what he’s told. It opens."), TEXT("Hold on"), TEXT("It’s only for a minute.")},
		{TEXT("Hall"), TEXT("Form 11(b). The green one or the red one."), TEXT("Green"), TEXT("APPROVED. It takes the same amount of ink."), TEXT("Red"), TEXT("It’s only a word.")},
		{TEXT("Kitchen"), TEXT("There’s a box marked DO NOT WRITE IN THIS SPACE."), TEXT("Write his name in it"), TEXT("Nobody ever finds it. It’s there, though."), TEXT("Leave it blank"), TEXT("You’ve never been any trouble.")},
		{TEXT("Room"), TEXT("There’s one word to take out. It doesn’t matter which."), TEXT("Put the brush down"), TEXT("It goes out with every word in it. Nobody knows what to do. They read it."), TEXT("Take one out"), TEXT("It’s so they know you’ve been.")},
		{TEXT("News"), TEXT("There’s a hole in the front page."), TEXT("SORRY, NO BREAD"), TEXT("It sells eleven copies. Nobody runs anywhere."), TEXT("The same again"), TEXT("You wrote very well about bread.")},
		{TEXT("Bakery"), TEXT("The sack says FILLER. The queue’s round the corner."), TEXT("Tell them there isn’t any"), TEXT("They swear at you for a bit, and then they go home alive."), TEXT("Bake it"), TEXT("They’d only be hungry.")},
		{TEXT("Ward"), TEXT("Twenty-nine. Thirty. He isn’t coming back."), TEXT("Do ten more"), TEXT("He doesn’t come back. But somebody’s got hold of him."), TEXT("Next"), TEXT("There are thirty more behind him.")},
		{TEXT("Works"), TEXT("This one’s nearly done. It only wants its pin."), TEXT("Leave the pin out"), TEXT("You draw a face on it, and you leave the pin out."), TEXT("Put it in"), TEXT("They count the pins.")}};
	return L;
}
static const TCHAR* const CK = TEXT("Clock");
static const FMercy* MercyOf(const FString& Map) { for (const FMercy& M : Mercies()) if (Map.Contains(M.Map)) return &M; return nullptr; }

// ---------------------------------------------------------------- somebody's last view, hung up behind their own eye
void AFFStage::BuildUp()
{
	Rse = MakeShared<FFFRise>(); AFFHero& M = *Me; Land = [](double, double) { return 0.0; }; M.Ground = [](float, float) { return 0.f; }; M.bSeated = true; M.bOn = false; M.Bob = M.Sway = 0; M.bBlinks = false; M.X = M.Z = 0; M.Eye = 1.5f; if (UMaterialInterface* B = Look(TEXT("M_Still"))) { Rse->Still = UMaterialInstanceDynamic::Create(B, this); Keep.Add(Rse->Still); M.Cam->PostProcessSettings.AddBlendable(Rse->Still, 1.f); }
	Every([this](float Dt) { Rse->K += Dt * .22f; if (Rse->Still) Rse->Still->SetScalarParameterValue(TEXT("K"), Rse->K); });
}
float FFLift(int32 I); // (FFKeep.cpp)
// from one place or hour to another inside a life: one picture is there and the next is somewhere else. The lids shut for it until 12-29, and that was blinking
// what stands near the eye right after a straight cut: its fine pieces are fetched now, not once it is in the picture (07: the noose was a crumpled lump for three pictures). Up to half a second or thirty pictures ahead
void FFAhead(const UStaticMeshComponent* Q)
{
	const UStaticMesh* M = Q ? Q->GetStaticMesh() : nullptr; if (!M || !M->GetRenderData() || !M->HasValidNaniteData()) return;
	const Nanite::FResources* R = M->GetRenderData()->NaniteResourcesPtr.Get(); if (!R) return;
	ENQUEUE_RENDER_COMMAND(FFAheadCmd)([R](FRHICommandListImmediate&) { GetRendererModule().PrefetchNaniteResource(R, 30); });
}
// Whoever holds a sheet holds it by both lower corners: fingers behind it, the thumb before the corner, no word covered. It is a thing of its own (upright along Z, its face along Y) or a flat plane (its face along Z). bHis: he shows it to you, so his right hand is on your left. The numbers were tried on the hand itself, against a flat sheet: a palm before the paper puts the fingers through it. (Four of them hung in the air: the film, 12-29)
static void Corners(const UStaticMeshComponent* L, bool bHis, TFunctionRef<void(int32, const FVector&, const FVector&, const FVector&)> To)
{
	if (!L || !L->GetStaticMesh()) return; const FBox B = L->GetStaticMesh()->GetBoundingBox(); const FTransform& A = L->GetComponentTransform(); const FVector G = A.GetScale3D(); const bool bFlat = B.GetSize().Z < 1;
	const FVector X = A.GetUnitAxis(EAxis::X), N = A.GetUnitAxis(bFlat ? EAxis::Z : EAxis::Y), U = bFlat ? -A.GetUnitAxis(EAxis::Y) : A.GetUnitAxis(EAxis::Z), Low = A.GetLocation() + U * (bFlat ? -B.Max.Y * G.Y : B.Min.Z * G.Z);
	for (const int32 Sd : {0, 1})
	{
		const bool bRight = (Sd == 1) != bHis; const FVector Out = X * (bRight ? 1 : -1), Edge = Low + X * ((bRight ? B.Max.X : B.Min.X) * G.X);
		if (bHis) To(Sd, Edge - Out * 3.5 - N * 2.5, U * .955 - Out * .25 - N * .296, N * .878 + U * .296 + Out * .479); else To(Sd, Edge - Out * 4 - U - N * 1.5, U * .86 - Out * .266 - N * .435, N * .939 - Out * .343);
	}
}
// your own hands are there at once: they take .28 s otherwise, and so long nobody held the sheet, or the wheel of a car that was driving
void FFAtOnce(AFFStage* S) { TArray<AActor*> On; S->Me->GetAttachedActors(On); for (AActor* A : On) if (AFFFigure* F = ::Cast<AFFFigure>(A); F && F->Anim) for (FFFReach& H : F->Anim->Hand) if (H.Want > 0 && H.W < 1) { H.Rate = 1000; H.W = 1; } }
// your own two hands on it, where it is now. First the sheet, then the hand, then its skin
void FFMine(AFFStage* S, const UStaticMeshComponent* L)
{
	Corners(L, false, [S](int32 Sd, const FVector& P, const FVector& F, const FVector& N) { S->Grip(Sd, P, F, N, 0, false, 1000); });
	TArray<AActor*> On; S->Me->GetAttachedActors(On); for (AActor* A : On) if (AFFFigure* F = ::Cast<AFFFigure>(A); F && F->Reaching()) { F->AddTickPrerequisiteActor(S); F->AddTickPrerequisiteActor(S->Me); /* and the frame they hang on: it lies 50 cm lower while your hands are empty (14, 12-29) */ F->Body->AddTickPrerequisiteActor(F); } FFAtOnce(S);
}
// you let go: your hands come back to you and down, out of the picture, and are gone. (Let go in the air, one of them lay there before the desk: 14, the film, 12-29)
void FFLetGo(AFFStage* S)
{
	struct FAt { FVector P, F, N; }; TArray<FAt> At; TWeakObjectPtr<AFFFigure> Who; const FTransform L = S->Me->Rig->GetComponentTransform(); TArray<AActor*> On; S->Me->GetAttachedActors(On);
	for (AActor* A : On) if (AFFFigure* F = ::Cast<AFFFigure>(A); F && F->Anim && F->Reaching()) { Who = F; for (const FFFReach& H : F->Anim->Hand) At.Add(H.bLens ? FAt{H.To, H.ToF, H.ToN} : FAt{L.InverseTransformPosition(H.To), L.InverseTransformVectorNoScale(H.ToF), L.InverseTransformVectorNoScale(H.ToN)}); break; }
	if (At.Num() < 2) return; const TSharedRef<int32> Id = MakeShared<int32>(0); const TSharedRef<float> T = MakeShared<float>(0.f);
	*Id = S->Every([S, Who, At, Id, T](float Dt)
	{
		AFFFigure* F = Who.Get(); *T += Dt / .18f; const double V = FMath::SmoothStep(0.f, 1.f, *T);
		if (F && F->Anim && *T < 1) { for (const int32 Sd : {0, 1}) if (F->Anim->Hand[Sd].Want > 0) S->Grip(Sd, FMath::Lerp(At[Sd].P, FVector(24, Sd ? 17 : -17, -36), V), At[Sd].F, At[Sd].N, 0, true, 1000); return; }
		if (F && F->Anim) for (FFFReach& H : F->Anim->Hand) H.Want = H.W = 0; S->Ungrip(); S->Stop(*Id);
	});
}
// He shows you a sheet: his hands go to his hip, it comes up in them, and he holds it and turns after you. What it gives back: 1, he holds it; 0, he puts it away again; -1, gone at once, for a cut
TSharedRef<int32> FFHolds(AFFStage* S, AFFFigure* F, UStaticMeshComponent* L)
{
	const TSharedRef<int32> How = MakeShared<int32>(1), Id = MakeShared<int32>(0); if (!F || !L || !L->GetStaticMesh()) return How; const TSharedRef<float> Up = MakeShared<float>(-.5f); F->AddTickPrerequisiteActor(S); F->Body->AddTickPrerequisiteActor(F); // first the sheet, then his hands, then their skin
	const FBox B = L->GetStaticMesh()->GetBoundingBox(); const double Hi = B.Max.Z * L->GetComponentScale().Z, Lo = B.Min.Z * L->GetComponentScale().Z;
	*Id = S->Every([S, F, L, How, Id, Up, Hi, Lo](float Dt)
	{
		*Up = FMath::Clamp(*Up + (*How > 0 ? Dt : -Dt) / .6f, -.5f, 1.f); if (*How < 0 || (*How == 0 && *Up <= 0)) { L->SetVisibility(false); if (F->Anim) for (FFFReach& H : F->Anim->Hand) { H.Want = 0; if (*How < 0) H.W = 0; } S->Stop(*Id); return; }
		if (*How > 0) F->Face(S->Me->X, S->Me->Z, Dt); const FVector Fw(FMath::Sin(F->Ry), FMath::Cos(F->Ry), 0), At0 = F->Head() + Fw * 34 - FVector(0, 0, Hi + 13), Eye = S->Me->EyeAt() - At0, Y1 = (Fw * FMath::Max(30., FVector2D(Eye).Size()) + FVector::UpVector * Eye.Z).GetSafeNormal(), X1 = FVector::CrossProduct(Y1, FVector::UpVector).GetSafeNormal(), Z1 = FVector::CrossProduct(X1, Y1);
		// its lower edge comes straight up before him: his hands are on it, and must not go through his belly
		const double V = FMath::SmoothStep(0.f, 1.f, *Up), A = (1 - V) * 1.2; const FVector Y2 = Y1 * FMath::Cos(A) - Z1 * FMath::Sin(A), Z2 = Z1 * FMath::Cos(A) + Y1 * FMath::Sin(A);
		L->SetWorldLocationAndRotation(At0 + Z1 * Lo - FVector::UpVector * (35 * (1 - V)) - Z2 * Lo, FRotationMatrix::MakeFromYZ(Y2, Z2).ToQuat()); L->SetVisibility(*Up > 0); Corners(L, true, [F](int32 Sd, const FVector& P, const FVector& Fi, const FVector& N) { F->Reach(Sd, P, Fi, N, .06f, false, 1000); });
	});
	return How;
}
void FFStraight(AFFStage* S)
{
	AFFHero& M = *S->Me; M.Lid = 0; M.LidWant = -1; S->W->Black = 0; M.Yaw = M.WantYaw; M.Pitch = M.WantPitch; M.Pupil = M.PupilWant; M.Cam->PostProcessSettings.AutoExposureBias = M.PupilBase + M.Pupil; M.Sync();
	if (APlayerController* Pc = S->GetWorld()->GetFirstPlayerController()) if (Pc->PlayerCameraManager) Pc->PlayerCameraManager->SetGameCameraCutThisFrame();
	S->After(0, [S] { S->Me->Sync(); }); /* a car, a board or a map table puts the eye down later in the same frame */
}
static void Hang(AFFStage* S, const FFFAbove* A, UTexture* Own = nullptr) { FFFRise& K = *S->Rse; K.K = 0; if (!K.Still) return; UTexture* Tx = Own ? Own : A ? A->Saw : nullptr; if (Tx) K.Still->SetTextureParameterValue(TEXT("Shot"), Tx); K.Still->SetScalarParameterValue(TEXT("On"), !Tx ? 0 : Own ? 1 : FFLift(int32(A - AFFStage::Upstairs().GetData()))); /* the pictures of the questions are bright enough as they are */ }
// the one who is talking stands there too, on the dark ground under the sky
static void Comes(AFFStage* S)
{
	FFFRise& K = *S->Rse; if (!K.Still || S->Ticker) return; S->Ticker = S->GetWorld()->SpawnActor<AFFTock>(); if (!S->Ticker) return; const double X = -.10, Y = 1.244, Z = -1.25; S->Ticker->Stand(X, Y, Z, 0, .095f); S->Ticker->Wake(); S->Ticker->LookAt = [S] { return S->Me->EyeAt(); }; K.Still->SetScalarParameterValue(TEXT("Thru"), 1);
	FPostProcessSettings& Pp = S->Me->Cam->PostProcessSettings; Pp.bOverride_AutoExposureMethod = true; Pp.AutoExposureMethod = AEM_Manual; Pp.bOverride_AutoExposureApplyPhysicalCameraExposure = true; Pp.AutoExposureApplyPhysicalCameraExposure = false;
	auto Lit = [S](FVector P, FLinearColor Col, float Cd) { UPointLightComponent* L = NewObject<UPointLightComponent>(S); L->SetupAttachment(S->GetRootComponent()); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(Cd); L->SetLightColor(Col); L->SetAttenuationRadius(300); L->SetSourceRadius(9); L->SetCastShadows(true); L->RegisterComponent(); L->SetWorldLocation(P); S->Keep.Add(L); };
	Lit(FFSpace::P(X + .45, Y + .55, Z + .75), FLinearColor(1, .90f, .78f), 1.6f); Lit(FFSpace::P(X - .30, Y + .70, Z - .45), FLinearColor(.80f, .90f, 1), 2.4f); /* a little from the front, and the sky behind him */
	S->Every([S](float) { if (S->Ticker && S->W->Who == TEXT("Clock") && S->W->LineT > .15f) S->Ticker->Say(.15f); }); UE_LOG(LogTemp, Display, TEXT("541| the clock stands under the last sky"));
}
static FFBeat Fades(AFFStage* S, float To, float Sec) { const TSharedPtr<FFFWords> W = S->W; const float A = W->TallyA; co_await S->C.Tween(Sec, [W, A, To](float Q) { W->TallyA = FMath::Lerp(A, To, Q); }, false); }
// you are looking out of somebody. From a little further back you can see who
FFBeat AFFStage::Outwards(int32 I, float Sec, float Far)
{
	UMaterialInstanceDynamic* D = Me->Dive; if (!D || !Upstairs().IsValidIndex(I)) co_return; const FFFAbove Q = Upstairs()[I]; if (Q.Saw) D->SetTextureParameterValue(TEXT("Last"), Q.Saw); D->SetVectorParameterValue(TEXT("Iris"), Q.Iris); D->SetVectorParameterValue(TEXT("Skin"), Q.Skin); D->SetScalarParameterValue(TEXT("Grime"), Q.Grime); D->SetVectorParameterValue(TEXT("Sac"), FLinearColor(0, 0, 0)); const float Rf = Q.Saw ? .9f : 0;
	auto Set = [D, Far, Rf](float K) { D->SetScalarParameterValue(TEXT("Z"), .80f * FMath::Pow(Far / .80f, K)); D->SetScalarParameterValue(TEXT("Pr"), FMath::Lerp(.90f, .30f, FMath::SmoothStep(0.f, 1.f, K))); D->SetScalarParameterValue(TEXT("Open"), FMath::Lerp(1.04f, .80f, K)); D->SetScalarParameterValue(TEXT("Refl"), Rf * K * K); }; Set(0); Under(true); co_await C.Tween(Sec, Set, false);
}
// out of the picture of the eye and into what it saw
FFBeat AFFStage::Inside_(int32 I, float Sec, float Up_)
{
	UMaterialInstanceDynamic* D = Me->Dive; co_await C.Tween(Sec, [D](float K) { if (D) D->SetScalarParameterValue(TEXT("Pr"), FMath::Lerp(.30f, .36f, K)); }); (void)Up_; { const FMercy* Q = MercyOf(Upstairs()[I].Map); Hang(this, &Upstairs()[I], Q ? Rse->Asks.FindRef(Q->Map) : nullptr); } Under(false); FFStraight(this);
}

// ---------------------------------------------------------------- one second each
FFBeat AFFStage::BackUp()
{
	AFFHero& M = *Me; TArray<FFFAbove>& U = Upstairs(); if (U.IsEmpty()) { Order(U); for (FFFAbove& A : U) if (UTexture2D* Tx = FFPicture(FFStillAt(A.Map + TEXT(".png")), false)) A.Saw = Tx; } if (U.IsEmpty()) co_return; if (Round(TEXT("Up")) > 0 || (From >= 1 && From < 900)) { co_await AfterHim(); co_return; }
	FFFRise& K = *Rse; TSharedRef<int32> P = MakeShared<int32>(0); W->Black = 1; for (const FMercy& Q : Mercies()) if (UTexture2D* Tx = FFPicture(FFStillAt(FString(TEXT("ask_")) + Q.Map + TEXT(".jpg")), false)) K.Asks.Add(Q.Map, Tx); UE_LOG(LogTemp, Display, TEXT("541| %d of %d questions have their picture"), K.Asks.Num(), Mercies().Num()); Hang(this, &U.Last()); M.Lid = M.LidWant = 0; Hush(); Music(TEXT("grand")); Go(.9f, [this](float Q) { W->Black = 1 - Q; }); co_await C.Wait(1.4f);
	for (int32 I = U.Num() - 1; I > 0; I--)
	{
		const bool bQuick_ = K.All > 3 && FCString::Stristr(FCommandLine::Get(), TEXT("FFReel=")) != nullptr; const FMercy* A = MercyOf(U[I].Map); Sfx(TEXT("dive"), .6f, 0, 0, A ? 1.7f : 2.6f); co_await Outwards(I, A ? (bQuick_ ? .9f : 1.3f) : .42f, A ? 2.7f : 2.1f); if (!A) { Hang(this, &U[I]); Under(false); Sfx(TEXT("tick")); co_await C.Wait(.10f); continue; }
		FString Who = U[I].Who, Age; U[I].Who.Split(TEXT(","), &Who, &Age); W->Tally = FFAtOf(U[I].Map); W->Under = Who + TEXT(", ") + FFJobOf(U[I].Map); C.Run(Fades(this, 1, .2f)); co_await C.Wait(1.05f); C.Run(Fades(this, 0, .5f)); co_await Inside_(I, .2f, .45f); Sfx(TEXT("gasp"), .7f);
		{ FFFTable Q; Q.Title = A->Ask; Q.Ways = {{A->Other, FString()}, {A->Same, FString()}}; Q.Secs = bQuick_ ? 3.4f : 9; Q.Late = bQuick_ ? 0 : 1; co_await Pick(MoveTemp(Q), P); } const bool b = *P == 0; Past().Add(FName(*(FString(TEXT("fix_")) + A->Map)), b ? TEXT("yes") : TEXT("no")); K.All++; K.N += b; Sfx(b ? TEXT("ding") : TEXT("tock"), .5f); const FString L = b ? A->Then : A->Else; co_await Say(FString(), L, FMath::Clamp(L.Len() * .048f, 1.5f, bQuick_ ? 2.4f : 3.4f));
	}
	Past().Add(TEXT("fixed"), FString::FromInt(K.N)); co_await AtTheTop(1.9f); UE_LOG(LogTemp, Display, TEXT("541| back up: let off %d of %d"), K.N, K.All);
	co_await Say(CK, TEXT("There you go. Still five forty-one.")); co_await C.Sleep(.35f); co_await Say(CK, TEXT("That was everybody. It took you about a second.")); co_await C.Sleep(.35f);
	W->Under.Reset(); /* two lines, and they ran into the name */ co_await Say(CK, K.N == 0 ? TEXT("You did it all again on the way up, exactly the same. People do.") : K.N == K.All ? TEXT("You let every single one of them off. I’ve been counting since there was a since, and I’ve never had to write that down.") : K.N > K.All / 2 ? TEXT("You let some of them off, on the way up. I noticed. I notice everything, it’s all I’m for.") : TEXT("You let one or two of them off, on the way up. I noticed.")); co_await C.Sleep(.9f);
	co_await Say(CK, TEXT("No. Hang on. That isn’t everybody.")); co_await C.Sleep(.5f); co_await Say(CK, TEXT("There’s one in between. Nobody’s ever noticed him. He’s why it’s stuck.")); co_await C.Sleep(.6f); Go(1, [this](float Q) { W->Black = Q; W->TallyA = 1 - Q; }); co_await C.Wait(1.2f); Hush(); Leave();
}
// the first of them, and the second it all happens in
FFBeat AFFStage::AtTheTop(float Sec)
{
	TArray<FFFAbove>& U = Upstairs(); Sfx(TEXT("dive"), .8f, 0, 0, 1.2f); co_await Outwards(0, Sec, 2.7f); Comes(this); /* unseen behind the eye, and ready when you are through it */ co_await C.Wait(1.4f); Music(nullptr); Loop(TEXT("wind"), .2f); co_await Inside_(0, .3f, 1.6f); FString Who = U[0].Who, Age; U[0].Who.Split(TEXT(","), &Who, &Age); W->Tally = TEXT("5:41"); W->Under = U[0].Who + TEXT(", soldier"); co_await Fades(this, 1, .5f); co_await C.Wait(1.2f);
}

// ---------------------------------------------------------------- there was one in between
FFBeat AFFStage::AfterHim()
{
	const TArray<FFFAbove>& U = Upstairs(); const bool bCold = Past().FindRef(TEXT("coat")) != TEXT("on"); Hang(this, &U[0]); Comes(this); Me->Lid = Me->LidWant = 1; W->Black = 1; Loop(TEXT("wind"), .2f); co_await C.Wait(.5f); W->Black = 0; co_await Lids(0, 1.4f); W->Tally = TEXT("5:41"); W->Under = U[0].Who + TEXT(", soldier"); co_await Fades(this, 1, .5f); co_await C.Wait(1.2f);
	if (bCold) { co_await Say(CK, TEXT("Did you hear that? That was a tock. I’ve only ever had the tick.")); co_await C.Sleep(.35f); co_await Say(CK, TEXT("It can go to forty-two now. If anybody lets it.")); } else { co_await Say(CK, TEXT("Well. It was a very good coat.")); co_await C.Sleep(.35f); co_await Say(CK, TEXT("Still five forty-one, then. It’s got a button in it.")); } co_await C.Sleep(.8f);
	co_await Say(CK, TEXT("If you had five more minutes, what would you do with them?")); co_await C.Sleep(.6f); if (const FString Mem = Past().FindRef(TEXT("memory")); !Mem.IsEmpty()) { co_await Say(FString(), TEXT("“") + Mem.Left(180) + TEXT("”"), 4.4f); co_await Say(CK, TEXT("Nobody’s ever told me before. So I wrote it down.")); } else co_await Say(CK, TEXT("You didn’t put anything. That’s all right. Nobody ever does.")); co_await C.Sleep(.6f);
	co_await Say(CK, FCString::Atoi(*Past().FindRef(TEXT("date"))) >= 8 ? TEXT("They’re mine, these. I was saving them.") : TEXT("They’re not anybody’s, these. I had them spare.")); co_await C.Sleep(.4f); if (Past().FindRef(TEXT("spend")) == TEXT("yes")) { co_await Say(CK, TEXT("You said you’d spend them with me.")); co_await C.Sleep(.4f); } co_await Say(CK, TEXT("Go on, then.")); co_await C.Sleep(.6f);
	for (int32 I = 0; I <= 25; I++) { const int32 S = 41 * 60 - I * 12; W->Tally = FString::Printf(TEXT("5:%02d"), S / 60); if (Ticker) { Ticker->bTime = true; Ticker->bShut = false; Ticker->Hour = 5; Ticker->Minute = S / 60.; } Sfx(I % 2 ? TEXT("tick") : TEXT("tock"), 1.2f); co_await C.Wait(.16f - I * .004f); } Sfx(TEXT("ding"), 1.2f); co_await C.Wait(.5f); W->White = 1; W->TallyA = 0; co_await C.Wait(.15f); UE_LOG(LogTemp, Display, TEXT("541| wound back to 5:36")); Hush(); Leave();
}

// ---------------------------------------------------------------- what became of it all
class SFFRoll : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SFFRoll) {} SLATE_ARGUMENT(TSharedPtr<FFFRise>, Rise) SLATE_ARGUMENT(TArray<FString>, Lines) SLATE_END_ARGS()
	void Construct(const FArguments& A) // a line that begins with # is a heading, one with ~ is said more quietly, one with ! is the last word
	{
		K = A._Rise; TSharedPtr<FFFRise> D = K; SetVisibility(EVisibility::HitTestInvisible); const FLinearColor Milk(.88f, .84f, .74f); SAssignNew(Rows, SVerticalBox); for (const FString& L : A._Lines) { const TCHAR Q = L.IsEmpty() ? ' ' : L[0]; const bool bMark = Q == '#' || Q == '~' || Q == '!'; Rows->AddSlot().AutoHeight().HAlign(HAlign_Center).Padding(0, Q == '#' ? 54 : Q == '!' ? 80 : 5, 0, Q == '#' ? 12 : 5) [ SNew(STextBlock).Font(Q == '#' ? FFFace(TEXT("Besley-Bold.ttf"), 25) : Q == '!' ? FFFace(TEXT("Besley-Medium.ttf"), 30) : FFFace(TEXT("CourierPrime-Regular.ttf"), 16)).ColorAndOpacity(Q == '#' ? FLinearColor(.78f, .16f, .11f) : Q == '~' ? FLinearColor(.44f, .42f, .37f) : Milk).Justification(ETextJustify::Center).WrapTextAt(860).LineHeightPercentage(1.15f).Text(FText::FromString(bMark ? L.Mid(1) : L)) ]; }
		ChildSlot [ SNew(SDPIScaler).DPIScale_Lambda([this] { const float Tall = GetTickSpaceGeometry().GetLocalSize().Y; return Tall > 100 ? Tall / 720.f : 1.f; }) [ SNew(SOverlay)
			+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center) [ SNew(STextBlock).Font(FFFace(TEXT("Besley-Medium.ttf"), 29)).Justification(ETextJustify::Center).WrapTextAt(800).LineHeightPercentage(1.2f).Text_Lambda([D] { return FText::FromString(D->Text); }).ColorAndOpacity_Lambda([D, Milk] { FLinearColor C = Milk; C.A = D->Card; return FSlateColor(C); }) ]
			+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Top) [ SNew(SBox).HeightOverride(1).Clipping(EWidgetClipping::Inherit).Visibility_Lambda([D] { return D->bRoll ? EVisibility::HitTestInvisible : EVisibility::Collapsed; }) [ SNew(SOverlay) + SOverlay::Slot().VAlign(VAlign_Top) [ Rows.ToSharedRef() ] ] ] ] ];
	}
	virtual void Tick(const FGeometry& G, const double Now, const float Dt) override { SCompoundWidget::Tick(G, Now, Dt); K->Card = FMath::FInterpConstantTo(K->Card, K->CardWant, Dt, 1.6f); if (K->bRoll && Seen != GFrameCounter) { Seen = GFrameCounter; /* once a picture: while a film is made this is asked twice for each, and the names ran at 94 */ K->Slide += FMath::Min(float(FApp::GetDeltaTime()), .1f) * 47; Rows->SetRenderTransform(FSlateRenderTransform(FVector2f(0, 740 - K->Slide))); Over = K->Slide > Rows->GetDesiredSize().Y + 760; Last = K->Slide > Rows->GetDesiredSize().Y + 40; /* the last word stands there whole */ } }
	bool Over = false, Last = false; uint64 Seen = 0;
private:
	TSharedPtr<FFFRise> K; TSharedPtr<SVerticalBox> Rows;
};
void AFFStage::BuildEnd() { Rse = MakeShared<FFFRise>(); AFFHero& M = *Me; Land = [](double, double) { return 0.0; }; M.Ground = [](float, float) { return 0.f; }; M.bSeated = true; M.bOn = false; }
FFBeat AFFStage::Finale() // after her finger on the wall (Book/ch19.md): the return, filled in. No sum, and nobody says anything
{
	FFFRise& K = *Rse; AFFHero& M = *Me; W->Black = 1; M.Lid = M.LidWant = 0; Hush(); Music(nullptr); static const TCHAR* const Roll_[] = {TEXT("#5:41"), TEXT("#Persons"),
		TEXT("Ansel Halloran, private soldier"), TEXT("Emil Tarn, shell filler"), TEXT("Asha Varma, surgeon"), TEXT("Helmi, baker"), TEXT("Ambrose Vell, columnist"), TEXT("Clement Aldous, censor"), TEXT("Theodora Marchbanks, teacher of grammar"), TEXT("Gideon Stroud, politician"), TEXT("Wilfred Quayle, clerk"), TEXT("Lucian Ferrar, returning officer"), TEXT("Hector Sallow, player of chess"), TEXT("Cornelius Thrale, rag man"), TEXT("Maud Halloran, who sewed shirts"), TEXT("Odile Tarn, who filled shells, and draws"), TEXT("Inge Calloway, who counted them"),
		TEXT("#After"), TEXT("Homer, the Iliad, the last book"), TEXT("Leo Tolstoy, The Forged Coupon"), TEXT("Erich Maria Remarque, All Quiet on the Western Front"), TEXT("Nikolai Gogol, The Mantle"), TEXT("Edgar Lee Masters, Spoon River Anthology"), TEXT("Ambrose Bierce, An Occurrence at Owl Creek Bridge"), TEXT("#The game of chess"), TEXT("Hamppe against Meitner, Vienna, 1872. A draw."), TEXT("#The music"), TEXT("Schubert, The Organ Grinder"), TEXT("Bach, the crab canon from the Musical Offering"),
		TEXT("~"), TEXT("~Skies, trees, streets and props from Poly Haven, released into the public domain. Most of the people were lent by Microsoft Rocketbox."), TEXT("~Built with Fish Audio. Made with Unreal Engine. Unreal is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere."), TEXT("!Difference: 1")}; TArray<FString> L; for (const TCHAR* Q : Roll_) L.Add(Q);
	TSharedRef<SFFRoll> Rl = SNew(SFFRoll).Rise(Rse).Lines(L); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->AddViewportWidgetContent(Rl, 12); auto Skip = [this] { return Me->Pressed(TEXT("SpaceBar")) || Me->Pressed(TEXT("LeftMouseButton")) || Me->Pressed(TEXT("Enter")); }; co_await C.Wait(1.5f); Loop(TEXT("organ"), .5f); K.bRoll = true; co_await C.Wait(1); co_await C.WaitOr([Skip, Rl] { return Skip() || Rl->Last; }, 400); co_await C.WaitOr([Skip, Rl] { return Skip() || Rl->Over; }, 8);
	UE_LOG(LogTemp, Display, TEXT("541| the end: %d lines"), L.Num()); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->RemoveViewportWidgetContent(Rl); Hush(); co_await C.Wait(1.2f); Afresh(); Leave();
}
