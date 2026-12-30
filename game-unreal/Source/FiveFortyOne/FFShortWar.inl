// The short without a word (movie/short/shots.md), 17: two war rooms, one telephone. Part of FFPlan.cpp. -FFShort=s17a (from the left), s17b (from the right, everything mirrored but the map, and C6 on the same spot of the picture)
// -FFCd=2: the lamp twice as bright (to find the light without compiling)
#include "EngineUtils.h"
#include "FFBook.h"
#include "FFHud.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Engine/Canvas.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/SkyLight.h"
#include "Engine/TextureRenderTarget2D.h"
UTextureRenderTarget2D* FFGridMap(AFFStage* S); void FFStraight(AFFStage* S); void FFQuince(AFFFigure* F, FLinearColor By); // FFPost.cpp, FFUp.cpp, FFMedic.cpp
static int32 War17() { static const int32 Q = [] { FString V; FParse::Value(FCommandLine::Get(), TEXT("FFShort="), V); return V == TEXT("s17a") ? -1 : V == TEXT("s17b") ? 1 : 0; }(); return Q; }
static const TCHAR* WarBody() { return War17() > 0 ? TEXT("enemy_Military_Male_02") : TEXT("soldier_Military_Male_05"); }
static constexpr double WTOP = .78, WCZ = -.02; static FVector Wr(double X, double Y, double Z) { return FFSpace::P(500 + X, Y, Z); }
static const FVector OnHook17(0, 0, 13); /* as in FFOwner.cpp */ struct FWar { AFFFigure* He = nullptr; UStaticMeshComponent *Phone = nullptr, *Ear = nullptr, *Rule = nullptr, *RuleTop = nullptr, *Pin = nullptr, *Knob = nullptr; FVector Hook, PhoneAt; float Ring = 0; }; static TSharedPtr<FWar> Wa;
static FVector C6_() { return Wr(0, WTOP + .004, WCZ); }
static void WarSees(AFFStage* S, FVector E, FVector To, float Fov) { AFFHero& M = *S->Me; M.X = E.X / 100; M.Eye = float(E.Z / 100); M.Z = E.Y / 100; M.Y = 0; M.Fov = Fov; M.Sync(); M.Look(To); M.Yaw = M.WantYaw; M.Pitch = M.WantPitch; M.Sync(); FPostProcessSettings& Pp = M.Cam->PostProcessSettings; Pp.bOverride_DepthOfFieldFocalDistance = Pp.bOverride_DepthOfFieldFstop = true; Pp.DepthOfFieldFocalDistance = FVector::Dist(To, M.EyeAt()); Pp.DepthOfFieldFstop = 5.6f; }
static void WarBuild(AFFStage* S)
{
	Wa = MakeShared<FWar>(); FWar& K = *Wa; AFFHero& M = *S->Me; const double s = War17(); const bool b2 = s > 0; float Cd = 1; FParse::Value(FCommandLine::Get(), TEXT("FFCd="), Cd); S->Land = [](double, double) { return 0.0; }; AFFFigure::Floor = nullptr; M.Ground = [](float, float) { return 0.f; }; M.OnStep = nullptr; M.bBounds = false; M.bSeated = true; M.bOn = false; M.bBlinks = false; S->Gloom = [](const FVector&) { return .5f; };
	const TCHAR* Body = WarBody();
	for (TActorIterator<AExponentialHeightFog> It(S->GetWorld()); It; ++It) { It->GetComponent()->SetVolumetricFog(false); It->GetComponent()->SetVisibility(false); } for (TActorIterator<ADirectionalLight> It(S->GetWorld()); It; ++It) It->GetLightComponent()->SetIntensity(0); for (TActorIterator<ASkyLight> It(S->GetWorld()); It; ++It) It->GetLightComponent()->SetIntensity(0);
	// the table: rough planks here, black polished wood there. His side of it is where he stands
	const double Edge = b2 ? .37 : -.31, Mid = Edge - s * .80; if (b2) { FFBook::Block(S, nullptr, FVector(160, 110, 5), Wr(Mid, WTOP - .025, 0), FLinearColor(.020f, .010f, .008f), .28f); FFBook::Block(S, nullptr, FVector(150, 100, .3), Wr(Mid, WTOP - .0005, 0), FLinearColor(.012f, .030f, .020f), .96f); }
	else for (int32 I = 0; I < 6; I++) FFBook::Slab(S, nullptr, TEXT("MI_timber"), FVector(160, 18, 5), Wr(Mid + (I % 2) * .004, WTOP - .025, -.46 + I * .184), FRotator::ZeroRotator);
	FFBook::Block(S, nullptr, FVector(900, 10, 500), Wr(0, 1.5, -2.4), b2 ? FLinearColor(.030f, .038f, .050f) : FLinearColor(.050f, .034f, .022f), .95f);
	// the map. The middle of C6 is at (695, 695) of 2048
	{ UTextureRenderTarget2D* T = FFGridMap(S); T->UpdateResourceImmediate(false); UStaticMeshComponent* P = FFBook::Sheet(S, nullptr, FVector2D(50, 50), FFBook::Skin(S, T)); const double Of = (.5 - 695. / 2048) * .5; P->SetWorldLocation(Wr(Of, WTOP + .0035, WCZ + Of)); }
	// the telephone. The same one
	const FRotator Yw(0, -s * 90, 0); K.PhoneAt = Wr(s * .19, WTOP, .375); K.Phone = S->Put(TEXT("phonebank"), K.PhoneAt, Yw); { UMaterialInterface* Black_ = nullptr; for (int32 k = 0; k < K.Phone->GetNumMaterials(); k++) if (UMaterialInterface* Q = K.Phone->GetMaterial(k); Q && Q->GetName().EndsWith(TEXT("_0"))) Black_ = Q; for (int32 k = 0; k < K.Phone->GetNumMaterials(); k++) if (UMaterialInterface* Q = K.Phone->GetMaterial(k); Q && Q->GetName().EndsWith(TEXT("_5"))) K.Phone->SetMaterial(k, Black_); } // (its card says BANK) K.Hook = K.PhoneAt + Yw.RotateVector(OnHook17); K.Ear = S->Put(TEXT("earblack"), K.Hook, Yw); UE_LOG(LogTemp, Display, TEXT("541| the telephone is %s, its receiver %s"), *(K.Phone->GetStaticMesh() ? K.Phone->GetStaticMesh()->GetBounds().BoxExtent * 2 : FVector::ZeroVector).ToString(), *(K.Ear->GetStaticMesh() ? K.Ear->GetStaticMesh()->GetBounds().BoxExtent * 2 : FVector::ZeroVector).ToString());
	{ UTextureRenderTarget2D* T = FFBook::Blank(S, 1600, 160); FFBook::Draw(S, T, [](UCanvas* V, FVector2D Z) { FFBook::Fill(V, 0, 0, Z.X, Z.Y, FLinearColor(.40f, .245f, .095f)); for (int32 I = 0; I <= 150; I++) FFBook::Fill(V, 50 + I * 10, 0, 1.8, I % 10 ? I % 5 ? 26 : 42 : 62, FLinearColor(.03f, .017f, .010f)); for (int32 I = 1; I < 15; I++) FFBook::Print(V, FString::FromInt(I), TEXT("Besley-Medium.ttf"), 42, 50 + I * 100.f, 68, FLinearColor(.03f, .017f, .010f), .5f); }); T->UpdateResourceImmediate(false); K.Rule = FFBook::Block(S, nullptr, FVector(32, 3.2, .36), FVector(0, 0, -9000), FLinearColor(.36f, .21f, .08f), .45f); K.RuleTop = FFBook::Sheet(S, nullptr, FVector2D(32, 3.2), FFBook::Skin(S, T, .4f)); K.RuleTop->SetWorldLocation(FVector(0, 0, -9000)); }
	K.Pin = FFBook::Rod(S, nullptr, .13f, 2.2f, FVector(0, 0, -9000), FLinearColor(.55f, .55f, .55f), .25f, 1); K.Knob = FFBook::Rod(S, nullptr, 1, 1, FVector(0, 0, -9000), FLinearColor(.38f, .006f, .004f), .30f); K.Knob->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"))); K.Knob->SetWorldScale3D(FVector(.0105f));
	// he. No face: only what the lamp gets
	K.He = S->Fig(Body, 500 + Edge + s * .32, WCZ + .05, float(-s * HALF_PI), TEXT("idle")); K.He->Rx = b2 ? .30f : .26f; K.He->bLook = true; K.He->LookAt = [] { return C6_(); }; FFQuince(K.He, b2 ? FLinearColor(1.5f, 2.1f, 2.6f) /* white cotton */ : FLinearColor(.075f, .046f, .035f) /* brown leather */); K.He->Sync();
	{ USpotLightComponent* L = NewObject<USpotLightComponent>(S); L->SetupAttachment(S->GetRootComponent()); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(3.75f * Cd); L->SetLightColor(b2 ? FLinearColor(.70f, .86f, 1) : FLinearColor(1, .74f, .44f)); L->SetAttenuationRadius(420); L->SetOuterConeAngle(36); L->SetInnerConeAngle(24); L->SetSourceRadius(.8f); L->SetCastShadows(true); L->RegisterComponent(); const FVector At = Wr(-s * .20, 1.86, -.26); L->SetWorldLocationAndRotation(At, (Wr(s * .04, WTOP, .09) - At).Rotation()); S->Keep.Add(L); }
	{ UPointLightComponent* L = NewObject<UPointLightComponent>(S); L->SetupAttachment(S->GetRootComponent()); L->SetMobility(EComponentMobility::Movable); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(.09f * Cd); L->SetLightColor(b2 ? FLinearColor(.55f, .75f, 1) : FLinearColor(1, .66f, .40f)); L->SetAttenuationRadius(260); L->SetSourceRadius(20); L->SetCastShadows(false); L->SetSpecularScale(.2f); L->RegisterComponent(); L->SetWorldLocation(Wr(-s * .5, 1.3, .5)); S->Keep.Add(L); }
	S->Every([S](float Dt) { FWar& Q = *Wa; if (Q.Ring > 0) { const float R = Q.Ring * FMath::Sin(S->T * 130); Q.Ear->SetWorldLocation(Q.Hook + FVector(.05 * R, 0, .10 * FMath::Abs(R))); } });
}
static FFBeat War(AFFStage* S)
{
	FWar& K = *Wa; const double s = War17(); const int32 Near = s < 0 ? 1 : 0, Far_ = 1 - Near; const FRotator Yw(0, -s * 90, 0); S->W->Black = 1; S->W->White = 0; S->W->SkipKey = FString(); S->Me->Lid = 0; S->Me->LidWant = -1; S->Hush(); S->Music(nullptr); AFFFigure* He = K.He; const FVector F(-s, 0, 0), Dn(0, 0, -1), Out = Wr(s * .46, 1.02, -.06);
	const FVector Ea = Wr(-s * .10, 1.50, .98), Eb = Wr(-s * .03, 1.36, .66), Ta = Wr(s * .045, WTOP, .10), Tb = C6_(); auto Eye = [=](float Q) { const double u = Q * Q * (3 - 2 * Q); WarSees(S, FMath::Lerp(Ea, Eb, u), FMath::Lerp(Ta, Tb, u), FMath::Lerp(33.f, 18.f, float(u))); };
	auto Phone_ = [&K, He, Near, F, Dn](FVector At) { K.Ear->SetWorldLocation(At); He->Reach(Near, At + FVector(0, 0, 3.4) - F * 2.5, (F + Dn * .25).GetSafeNormal(), (Dn + F * -.25).GetSafeNormal(), .80f, false, 30); };
	auto Ruler_ = [&K, He, Far_, F, Dn, s](double X) { const FVector At = Wr(X, WTOP + .0065, WCZ + .0425); K.Rule->SetWorldLocation(At); K.RuleTop->SetWorldLocation(At + FVector(0, 0, .19)); He->Reach(Far_, At + FVector(s * 9.0, 0, 2.6), (F + Dn * .22).GetSafeNormal(), (Dn - F * .22).GetSafeNormal(), .22f, false, 30); };
	auto Pinned = [&K, He, Far_, s](FVector Tip, bool bHeld) { K.Pin->SetWorldLocation(Tip + FVector(0, 0, 1.1)); K.Knob->SetWorldLocation(Tip + FVector(0, 0, 2.3)); if (bHeld) He->Reach(Far_, Tip + FVector(-s, 0, 9.9), FVector(-s * .52, 0, -.85), FVector(s * .85, 0, -.52), .58f, false, 30); };
	He->Reach(Near, Wr(s * .42, .98, .30), F, Dn, .3f, false, 30); He->Reach(Far_, Out, F, Dn, .3f, false, 30); Eye(0); co_await S->C.Wait(1.4f); Eye(0); FFStraight(S);
	S->W->Black = 0; K.Ring = 1; S->Sfx(TEXT("phone"), .9f); co_await S->C.Tween(.55f, [=](float Q) { He->Reach(Near, FMath::Lerp(Wr(s * .42, .98, .30), Wa->Hook + FVector(0, 0, 8) - F * 2.5, double(FMath::SmoothStep(0.f, 1.f, Q))), (F + Dn * .25).GetSafeNormal(), (Dn - F * .25).GetSafeNormal(), .35f, false, 30); }, false);
	co_await S->C.Tween(.30f, [=](float Q) { He->Reach(Near, Wa->Hook + FVector(0, 0, FMath::Lerp(8., 3.4, double(Q))) - F * 2.5, (F + Dn * .25).GetSafeNormal(), (Dn - F * .25).GetSafeNormal(), FMath::Lerp(.35f, .80f, Q), false, 30); }, false); K.Ring = 0; S->Sfx(TEXT("lid_off"), .5f);
	S->Go(1.0f, [=](float Q) { const double u = FMath::SmoothStep(0.f, 1.f, Q); Phone_(FMath::Lerp(Wa->Hook, Wr(s * .40, 1.34, .24), u) + FVector(0, 0, FMath::Sin(Q * PI) * 5)); }); co_await S->C.Sleep(.45f); S->Go(3.0f, [=](float Q) { Eye(Q); });
	// the ruler, under the row
	S->Sfx(TEXT("sheet"), .5f); co_await S->C.Tween(.85f, [=](float Q) { Ruler_(FMath::Lerp(s * .52, .030, double(1 - FMath::Square(1 - Q)))); }, false); co_await S->C.Sleep(.35f);
	const FVector H0 = Wr(.030 + s * .09, WTOP + .035, WCZ + .0425); co_await S->C.Tween(.38f, [=](float Q) { He->Reach(Far_, FMath::Lerp(H0, Out, double(FMath::SmoothStep(0.f, 1.f, Q))), F, Dn, .3f, false, 30); }, false);
	// and the pin
	const FVector Up = Wr(s * .30, WTOP + .20, WCZ - .03), Ov = C6_() + FVector(0, 0, 3.4), In = C6_() - FVector(0, 0, .5); co_await S->C.Tween(.62f, [=](float Q) { Pinned(FMath::Lerp(Up, Ov, double(FMath::SmoothStep(0.f, 1.f, Q))), true); }, false); co_await S->C.Tween(.22f, [=](float Q) { Pinned(FMath::Lerp(Ov, In, double(Q * Q)), true); }, false); S->Sfx(TEXT("tick"), 1.2f, 0, 0, .7f); co_await S->C.Sleep(.40f);
	co_await S->C.Tween(.55f, [=](float Q) { He->Reach(Far_, FMath::Lerp(In + FVector(-s, 0, 9.9), Out, double(Q * Q)), FVector(-s * .7, 0, -.7), FVector(s * .7, 0, -.7), .5f, false, 30); }, false); co_await S->C.Sleep(1.1f);
	S->W->Black = 1; UE_LOG(LogTemp, Display, TEXT("541| short over")); co_await S->C.Sleep(2);
}
