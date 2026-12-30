// The same second, again. What happens if you don't
#include "FFStage.h"
#include "FFCountry.h"
#include "FFFigure.h"
#include "FFHero.h"
#include "FFHud.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Camera/PlayerCameraManager.h"

static constexpr double OZ = -112, SX = -11.70, SZ = OZ - 8.5; // where they sit down
static const TCHAR *const EM = TEXT("Emil"), *const YOU = TEXT("You");
static FVector On(double A, double B, double Y = 0) { return FFSpace::P(SX + A, Y, SZ + B); }
static void Zoom(AFFStage* S, float To, float Sec) { const float F0 = S->Me->Fov; S->Go(Sec, [S, F0, To](float K) { S->Me->Fov = FMath::Lerp(F0, To, K); }); }
static UPointLightComponent* Glow(AFFStage* S, FVector P, FLinearColor C, float Cd, float Reach) { UPointLightComponent* L = NewObject<UPointLightComponent>(S); L->SetupAttachment(S->GetRootComponent()); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(Cd); L->SetLightColor(C); L->SetAttenuationRadius(Reach * 100); L->SetSourceRadius(9); L->SetCastShadows(false); L->RegisterComponent(); L->SetWorldLocation(P); S->Keep.Add(L); return L; }
// somebody walks up, and stops
static FFBeat Comes(AFFStage* S, AFFFigure* F, double X, double Z, float Fast, AFFFigure* To) { F->Set(TEXT("walk"), 9); for (;;) { co_await S->C.Sleep(0); const double Dx = X - F->X, Dz = Z - F->Z, L = FMath::Sqrt(Dx * Dx + Dz * Dz); if (L < .12) break; const double St = FMath::Min(L, Fast * S->GetWorld()->GetDeltaSeconds()); F->X += Dx / L * St; F->Z += Dz / L * St; F->Face(F->X + Dx, F->Z + Dz, S->GetWorld()->GetDeltaSeconds()); } F->Set(TEXT("idle"), 4); F->Face(To->X, To->Z); }

// ---------------------------------------------------------------- you lowered it
FFBeat AFFStage::Spared(AFFFigure* V, UStaticMeshComponent*)
{
	AFFHero& M = *Me; const bool bCoat = Past().FindRef(TEXT("coat")) == TEXT("on"); Past().Add(TEXT("spared"), TEXT("yes")); Hint(FString(), 0); Goal(FString()); for (AFFFigure* F : Sq) if (F != Sq[0]) F->Show(false); M.bOn = false; M.bBlinks = false;
	// down it goes, and his does not: he is still looking along it. Nobody has told him about this
	{ TSharedRef<float> Lw = MakeShared<float>(0); const int32 Ev = Every([this, Lw](float) { Me->Lean = FMath::Max(Me->Lean, *Lw); }); Sfx(TEXT("sheet"), .5f); Turn(FFSpace::P(V->X, 1.42, V->Z), .8f); co_await C.Tween(.9f, [Lw](float Q) { *Lw = Q; }); Stop(Ev); } Hold(0); Hush(); Music(nullptr); Loop(TEXT("room"), .5f); Loop(TEXT("wind"), .2f); Zoom(this, 46, 2.6f); Glow(this, FFSpace::P(V->X + .5, 1.75, V->Z + 1.1), FLinearColor(1, .69f, .39f), 1.9f, 3.4f);
	co_await C.Sleep(2.0f); V->LookAt = [V] { return FFSpace::P(V->X + 2.2, .9, V->Z + 1.6); }; co_await C.Sleep(.9f); V->LookAt = [this] { return Me->EyeAt(); }; co_await C.Sleep(1.3f); V->Set(TEXT("hold"), 2.4f); Sfx(TEXT("sheet"), .4f); co_await C.Sleep(1.9f);
	// what time it is
	auto Shows = [this](const TCHAR* L, float A, float Sec) -> FFBeat { W->Big = L; const float A0 = W->BigA; co_await C.Tween(Sec, [this, A0, A](float Q) { W->BigA = FMath::Lerp(A0, A, Q); }); }; co_await Shows(TEXT("5:41"), .85f, .8f); co_await C.Sleep(.7f);
	if (bCoat) // it was a very good coat, and one of its buttons has been in the works of it all this time
	{
		for (int32 I = 0; I < 3; I++) { Sfx(TEXT("tick"), 1.5f); W->BigA = .45f; co_await C.Tween(.22f, [this](float Q) { W->BigA = FMath::Lerp(.45f, .85f, Q); }); co_await C.Sleep(.55f - I * .1f); }
		co_await C.Tween(.3f, [this](float Q) { W->BigA = .85f * (1 - Q); }); const FVector To = FFSpace::P(FMath::Lerp(V->X, M.X, .35), .012, FMath::Lerp(V->Z, M.Z, .35)); UStaticMeshComponent* Bt = Put(TEXT("button"), To + FVector(0, 0, 210)); Turn(To, .5f); Zoom(this, 22, .8f); co_await C.Tween(.62f, [Bt, To](float Q) { Bt->SetWorldLocationAndRotation(To + FVector(0, 0, 210 * (1 - Q * Q)), FRotator(700 * Q, 300 * Q, 0)); }, false); Bt->SetWorldRotation(FRotator(0, 40, 90)); Sfx(TEXT("click"), .9f); co_await C.Tween(.22f, [Bt, To](float Q) { Bt->SetWorldLocation(To + FVector(3 * Q, 0, 9 * FMath::Sin(Q * PI))); }, false); Sfx(TEXT("click"), .5f); co_await C.Sleep(1.3f); Turn(FFSpace::P(V->X, 1.42, V->Z), .9f); Zoom(this, 46, .9f); co_await Shows(TEXT("5:41"), .85f, .5f); co_await C.Sleep(.5f);
	}
	Sfx(TEXT("tock"), 2); W->Big = TEXT("5:42"); co_await C.Sleep(1.9f); co_await Shows(TEXT("5:42"), 0, .9f); co_await C.Sleep(.6f);
	// one more, because there is always one more
	{ const double X = -7.6, Z = OZ + 4.4; UStaticMeshComponent* Sh = Put(TEXT("dud"), FFSpace::P(X, 9, Z), FRotator(-5, 160, 6)); Sfx(TEXT("whoosh")); Zoom(this, 58, .5f); co_await C.Sleep(.55f); co_await C.Tween(.09f, [Sh, X, Z](float K) { Sh->SetWorldLocation(FFSpace::P(X, FMath::Lerp(9., -.02, double(K)), Z)); }, false); Sfx(TEXT("thud"), 1.4f); M.Shake = .5f; const bool bPin = Past().FindRef(TEXT("fix_Works")) != TEXT("yes"); Turn(FFSpace::P(X, bPin ? .6 : .42, Z), .7f); if (bPin) co_await C.Sleep(2.4f); else { co_await C.Sleep(1.1f); Zoom(this, 10.5f, 1.2f); co_await C.Sleep(1.5f); } if (!bPin) { co_await Say(FString(), TEXT("It doesn’t go off. Somebody has drawn a face on it. Somebody has left the pin out."), 3.6f); Zoom(this, 46, .8f); co_await C.Sleep(.8f); } else { Boom(X, Z, 1.2f, false); Sfx(TEXT("boom"), 1.3f); Sh->DestroyComponent(); M.Shake = 1.1f; Go(.7f, [this](float K) { W->White = .8f * (1 - K); }); co_await C.Sleep(2.2f); } }
	co_await Sits(V);
}
// both of them sit down, and nobody counts anybody
FFBeat AFFStage::Sits(AFFFigure* V)
{
	AFFHero& M = *Me; M.bOn = false; M.bBounds = false; Hold(0); W->Roll.Reset(); Put(TEXT("wooden_military_crate"), On(0, 0)); { UStaticMeshComponent* G = Put(TEXT("rifle"), On(-.55, 1.05, .035)); G->SetWorldRotation(FQuat(FVector::UpVector, -1.9) * FQuat(FVector::XAxisVector, -1.45)); } { UStaticMeshComponent* G = Put(TEXT("rifle"), On(-.95, .80, .035)); G->SetWorldRotation(FQuat(FVector::UpVector, -1.6) * FQuat(FVector::XAxisVector, -1.45)); } V->Drop(); V->Set(TEXT("sit"), 99); V->At(SX - .30, 0, SZ + .02, 0); Glow(this, On(.6, 1.5, 1.9), FLinearColor(1, .72f, .42f), 3.4f, 5);
	{ const double X0 = M.X, Z0 = M.Z; const float E0 = M.Eye; M.bSeated = true; Zoom(this, 47, 2.4f); Go(2.4f, [this, X0, Z0, E0](float K) { Me->X = FMath::Lerp(X0, SX + .08, double(K)); Me->Z = FMath::Lerp(Z0, SZ + 2.05, double(K)); Me->Eye = FMath::Lerp(E0, 1.16f, K); }); const FVector Look_ = On(bBram ? .4 : .08, 0, .95); const int32 Ev = Every([this, Look_](float) { Me->Look(Look_); }); co_await C.Sleep(2.6f); Stop(Ev); M.bLimYaw = true; M.YawLo = M.WantYaw - .6f; M.YawHi = M.WantYaw + .6f; M.bOn = true; } Sfx(TEXT("thud"), .4f); V->bLook = true; V->LookAt = [this] { return Me->EyeAt(); }; co_await C.Sleep(1.4f);
	co_await Say(EM, TEXT("That was one of mine."), 0, V); co_await C.Sleep(2.4f); co_await Say(EM, TEXT("Where are your trousers?"), 0, V); co_await Say(YOU, TEXT("Thursday.")); co_await Say(EM, TEXT("Ah."), 0, V); co_await C.Sleep(.9f);
	if (bBram && Sq.Num()) { AFFFigure* B = Sq[0]; B->bAlive = true; B->bHold = true; B->Show(true); B->Drop(); B->At(-8.4, 0, OZ - 2.4, PI); C.Run(Comes(this, B, SX + 1.2, SZ + .28, 1.9f, V)); co_await C.Sleep(3.6f); B->bLook = true; B->LookAt = [V] { return V->Head(); }; co_await Say(TEXT("Bram"), TEXT("Is he one of theirs?"), 0, B); co_await Say(YOU, TEXT("He’s one of mine.")); co_await C.Sleep(.5f); }
	{
		AFFFigure* B = Fig(TEXT("blue_Male_Adult_06"), -9.7, OZ - 10.9, -HALF_PI, TEXT("walk")); B->Tired = .5f; UStaticMeshComponent* Cig = Put(TEXT("cigarette"), FVector::ZeroVector, FRotator::ZeroRotator, 1, B->GetRootComponent()); UMaterialInterface* const Ember = Cig->GetMaterial(1); if (Ember) Cig->SetMaterial(1, Cig->GetMaterial(0)); /* he asks for a light: until then it does not burn */ UPointLightComponent* Tip = Glow(this, FVector::ZeroVector, FLinearColor(1, .22f, .04f), 0, .6f); Every([B, Cig, Tip](float) { const FVector F(FMath::Sin(B->Ry), FMath::Cos(B->Ry), 0), P = (B->Body->GetSocketLocation(B->Bone(TEXT("LEye"))) + B->Body->GetSocketLocation(B->Bone(TEXT("REye")))) * .5 + F * 4.5 - FVector(0, 0, 6.6); Cig->SetWorldLocationAndRotation(P, FRotator(-6, FMath::RadiansToDegrees(-B->Ry), 0)); Tip->SetWorldLocation(P + F * 8); });
		co_await Comes(this, B, SX + .10, OZ - 10.8, 1.5f, V); co_await Comes(this, B, SX + .52, OZ - 9.45, 1.5f, V); B->bLook = true; B->LookAt = [this] { return Me->EyeAt(); }; co_await Say(TEXT("Him"), TEXT("Has anyone got a light?"), 0, B); Sfx(TEXT("flick")); co_await C.Sleep(.5f); if (Ember) Cig->SetMaterial(1, Ember); Tip->SetIntensity(.010f); Every([this, B](float Dt) { if (Chance(Dt * 3)) Smoke(B->Head() + FVector(0, 0, 4), 4, .16f, FLinearColor(.5f, .5f, .52f)); });
	}
	co_await C.Sleep(1.6f); Music(TEXT("warm")); if (const FString Mem = Past().FindRef(TEXT("memory")); !Mem.IsEmpty()) { co_await Say(FString(), TEXT("“") + Mem.Left(160) + TEXT("”"), 4); } co_await C.Sleep(2.2f); // (what you said you wanted them for)
	co_await Say(EM, TEXT("Have you got anything to eat?"), 0, V); co_await C.Sleep(1); M.bBlinks = false; co_await Lids(1, 3.2f); W->Black = 1; Hush(); UE_LOG(LogTemp, Display, TEXT("541| lowered it, and so did he%s"), bBram ? TEXT(", and pulled Bram down") : TEXT("")); co_await C.Wait(1.5f); Leave();
}

// ---------------------------------------------------------------- you did it again
FFBeat AFFStage::Regardless(AFFFigure* V, UStaticMeshComponent*)
{
	AFFHero& M = *Me; M.bOn = false; Hold(0); Hush(); Music(nullptr); Loop(TEXT("wind"), .25f); Turn(FFSpace::P(V->X, .4, V->Z + .4), 1.2f); Zoom(this, 48, 2.4f); co_await C.Sleep(3.2f);
	W->Black = 1; Hush(); Sfx(TEXT("tick"), 2); W->Big = TEXT("5:41"); for (int32 I = 1; I <= 30; I++) { W->BigA = I / 30.f; co_await C.Wait(.03f); } co_await C.Wait(1.6f); for (int32 I = 30; I >= 0; I--) { W->BigA = I / 30.f; co_await C.Wait(.02f); }
	// the question lies under the black of the screen (desk 9, screen 10), and nobody ever saw it: forty seconds of nothing. So the lens goes black instead (12-28, 5:56 PM)
	if (const APlayerController* Pc = GetWorld()->GetFirstPlayerController(); Pc && Pc->PlayerCameraManager) { Pc->PlayerCameraManager->SetManualCameraFade(1, FLinearColor::Black, false); W->Black = 0; }
	TSharedRef<int32> P = MakeShared<int32>(0); { FFFTable Q; Q.Title = TEXT("Five forty-one."); Q.Ways = {{TEXT("Five more minutes"), Again > 3 ? TEXT("He’s stopped asking you what for.") : TEXT("You could just not.")}, {TEXT("That’ll do"), TEXT("It’s been a second.")}}; Q.Secs = 40; Q.Late = 1; co_await Pick(MoveTemp(Q), P); } W->Black = 1;
	UE_LOG(LogTemp, Display, TEXT("541| shot the man in the doorway. Again (%d)"), Again); Past().Add(TEXT("again"), FString::FromInt(Again)); co_await C.Wait(.4f); Leave(*P == 0 ? 1 : 0);
}
