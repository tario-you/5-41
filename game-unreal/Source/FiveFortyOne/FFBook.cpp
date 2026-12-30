// What the book goes by, made once: see FFBook.h
#include "FFBook.h"
#include "CanvasItem.h"
#include "FFFigure.h"
#include "FFHero.h"
#include "FFHud.h"
#include "FFStage.h"
#include "KismetProceduralMeshLibrary.h"
#include "ProceduralMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Kismet/KismetRenderingLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/PackageName.h"
#include "Rendering/SlateRenderer.h"

// ================================================================ a sheet, and what is on it
UTextureRenderTarget2D* FFBook::Blank(AFFStage* S, int32 W, int32 H)
{
	UTextureRenderTarget2D* T = NewObject<UTextureRenderTarget2D>(S); T->RenderTargetFormat = RTF_RGBA16f; T->ClearColor = FLinearColor::Black; T->bForceLinearGamma = true; T->TargetGamma = 1; T->AddressX = T->AddressY = TA_Wrap; T->InitAutoFormat(W, H); T->UpdateResourceImmediate(true); S->Keep.Add(T); return T;
}
static int32 Fills0 = 0; // how much has been drawn in this one go
void FFBook::Draw(AFFStage* S, UTextureRenderTarget2D* To, TFunctionRef<void(UCanvas*, FVector2D)> What) { Fills0 = 0; UCanvas* V = nullptr; FVector2D Sz; FDrawToRenderTargetContext Cx; UKismetRenderingLibrary::BeginDrawCanvasToRenderTarget(S, To, V, Sz, Cx); if (V) What(V, Sz); UKismetRenderingLibrary::EndDrawCanvasToRenderTarget(S, Cx); if (S->T < 2 || Fills0 > 300) FlushRenderingCommands(); /* everything big goes to the chip by itself: seven cards of a thousand dots each in one go, or a map of twenty-seven thousand in the middle of a scene, and it had no room left for the picture (d3 twelve times, s20 fifteen, 12-29) */ }
UMaterialInstanceDynamic* FFBook::Skin(AFFStage* S, UTextureRenderTarget2D* T, float Rough) { UMaterialInstanceDynamic* I = UMaterialInstanceDynamic::Create(S->Look(TEXT("M_Page")), S); I->SetTextureParameterValue(TEXT("Page"), T); I->SetScalarParameterValue(TEXT("Rough"), Rough); S->Keep.Add(I); return I; }
static UStaticMeshComponent* Shape(AFFStage* S, USceneComponent* On, const TCHAR* N)
{
	UStaticMeshComponent* B = NewObject<UStaticMeshComponent>(S); B->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), N, N))); B->SetMobility(EComponentMobility::Movable); B->SetCollisionEnabled(ECollisionEnabled::NoCollision); B->SetupAttachment(On ? On : S->GetRootComponent()); B->RegisterComponent(); return B;
}
UStaticMeshComponent* FFBook::Sheet(AFFStage* S, USceneComponent* On, FVector2D Cm, UMaterialInterface* M) { UStaticMeshComponent* B = Shape(S, On, TEXT("Plane")); B->SetRelativeScale3D(FVector(Cm.X / 100, Cm.Y / 100, 1)); B->SetMaterial(0, M); return B; }
UStaticMeshComponent* FFBook::Block(AFFStage* S, USceneComponent* On, FVector Cm, FVector At, FLinearColor Col, float Rough, FRotator Rot, float Metal)
{
	UStaticMeshComponent* B = Shape(S, On, TEXT("Cube")); B->SetRelativeTransform(FTransform(Rot, At, Cm / 100)); const bool bWear = FPackageName::DoesPackageExist(TEXT("/Game/Look/M_Worn")); UMaterialInstanceDynamic* I = UMaterialInstanceDynamic::Create(S->Look(bWear ? TEXT("M_Worn") : TEXT("M_Tape")), S);
	I->SetVectorParameterValue(bWear ? TEXT("BaseColorFactor") : TEXT("Colour"), Col); I->SetScalarParameterValue(bWear ? TEXT("RoughnessFactor") : TEXT("Rough"), Rough); if (bWear) I->SetScalarParameterValue(TEXT("MetallicFactor"), Metal); B->SetMaterial(0, I); return B;
}
UStaticMeshComponent* FFBook::Rod(AFFStage* S, USceneComponent* On, float Wide, float Tall, FVector At, FLinearColor Col, float Rough, float Metal)
{
	UStaticMeshComponent* B = Shape(S, On, TEXT("Cylinder")); B->SetRelativeTransform(FTransform(FQuat::Identity, At, FVector(Wide, Wide, Tall) / 100)); const bool bWear = FPackageName::DoesPackageExist(TEXT("/Game/Look/M_Worn")); UMaterialInstanceDynamic* I = UMaterialInstanceDynamic::Create(S->Look(bWear ? TEXT("M_Worn") : TEXT("M_Tape")), S); I->SetVectorParameterValue(bWear ? TEXT("BaseColorFactor") : TEXT("Colour"), Col); I->SetScalarParameterValue(bWear ? TEXT("RoughnessFactor") : TEXT("Rough"), Rough); if (bWear) I->SetScalarParameterValue(TEXT("MetallicFactor"), Metal); B->SetMaterial(0, I); return B;
}
UStaticMeshComponent* FFBook::Slab(AFFStage* S, USceneComponent* On, const TCHAR* Stuff, FVector Cm, FVector At, FRotator Rot, FLinearColor Tint)
{
	UStaticMeshComponent* B = Shape(S, On, TEXT("Cube")); B->SetRelativeTransform(FTransform(Rot, At, Cm / 100)); UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Look/Set/%s.%s"), Stuff, Stuff)); if (!M) return B; UMaterialInstanceDynamic* I = UMaterialInstanceDynamic::Create(M, S);
	const bool bFlat = Cm.Z < Cm.X && Cm.Z < Cm.Y; const double U = bFlat ? Cm.X : FMath::Max(Cm.X, Cm.Y), V = bFlat ? Cm.Y : Cm.Z; I->SetVectorParameterValue(TEXT("OS"), FLinearColor(FMath::Frac(At.X * .0031), FMath::Frac(At.Y * .0047), U / 200, V / 200)); I->SetScalarParameterValue(TEXT("Muddy"), -.45f); I->SetScalarParameterValue(TEXT("WetK"), 0); if (Tint.A > 0) { I->SetVectorParameterValue(TEXT("Tint"), Tint); I->SetVectorParameterValue(TEXT("Tint2"), Tint * 1.5f); } B->SetMaterial(0, I); return B;
}
USceneComponent* FFBook::Joint(AFFStage* S, USceneComponent* On, FVector At) { USceneComponent* R = NewObject<USceneComponent>(S); R->SetMobility(EComponentMobility::Movable); R->SetupAttachment(On ? On : S->GetRootComponent()); R->RegisterComponent(); R->SetRelativeLocation(At); return R; }
void FFBook::Fill(UCanvas* V, double X, double Y, double A, double B, FLinearColor Col) { Fills0++; FCanvasTileItem I(FVector2D(X, Y), FVector2D(A, B), Col); I.BlendMode = SE_BLEND_Translucent; V->DrawItem(I); }
void FFBook::Dot(UCanvas* V, double X, double Y, double Rad, FLinearColor Col) { Fills0++; if (Rad < 1.6) { Fill(V, X - Rad, Y - Rad, Rad * 2, Rad * 2, Col); return; } FCanvasNGonItem I(FVector2D(X, Y), FVector2D(Rad, Rad), Rad < 5 ? 8 : 16, Col); I.BlendMode = SE_BLEND_Translucent; V->DrawItem(I); }
float FFBook::Print(UCanvas* V, const FString& S, const TCHAR* Font, float Px, float X, float Y, FLinearColor Col, float Mid)
{
	const FSlateFontInfo F = FFFace(Font, Px); const float W = FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(S, F).X; FCanvasTextItem I(FVector2D(X - W * Mid, Y), FText::FromString(S), F, Col); I.BlendMode = SE_BLEND_Translucent; V->DrawItem(I); return W;
}

const TCHAR* FFBook::Heard(const TCHAR* New, const TCHAR* Old) { return FPackageName::DoesPackageExist(FString(TEXT("/Game/Sound/")) + New) ? New : Old; }

// ================================================================ a hand that writes
// One letter after another, stroke by stroke, as a man writes who learned it at school and does it seldom. Units: 6.6 is a capital, 4 a small letter; y goes up from the line. The first number is how far on the next one begins; a stroke that begins with ! is straight from point to point, the others are bent through their points
static const TMap<TCHAR, const TCHAR*>& Glyphs()
{
	static const TMap<TCHAR, const TCHAR*> G = {
		{'a', TEXT("4.5|3.2,3.3 2.1,4 .8,3.5 .2,2 .8,.3 2,.2 3.1,1.5 3.3,3.8 3.2,1.2 3.6,.1 4.5,.6")}, {'b', TEXT("4|.6,7 .5,3.5 .5,.3 .6,2.6 1.7,3.9 3,3.5 3.4,2 2.8,.4 1.5,0 .5,.7")}, {'c', TEXT("3.6|3,3.3 2,4 .8,3.4 .3,2 .8,.5 2,0 3.4,.8")}, {'d', TEXT("4.4|3.1,3.1 2.1,4 .8,3.5 .2,2 .8,.3 2,.1 3.1,1.2|3.3,7.1 3.2,3 3.3,.8 3.7,.1 4.4,.5")},
		{'e', TEXT("3.8|.4,1.9 1.8,2.2 3,2.9 2.5,3.9 1.4,3.9 .5,3 .3,1.6 1,.3 2.2,0 3.6,.9")}, {'f', TEXT("2.8|3,6.4 2.2,7 1.4,6.2 1.3,3 1.2,0|.2,3.9 2.6,4.1")}, {'g', TEXT("4|3.1,3.2 2.1,4 .8,3.5 .3,2.2 .9,.7 2,.6 3.1,1.8 3.3,3.9 3.2,-1 2.5,-2.7 1.3,-2.9 .2,-2.1")}, {'h', TEXT("4.5|.6,7 .5,3 .5,0 .6,2.3 1.7,3.9 2.8,3.6 3,2 3.1,.6 3.6,0 4.4,.6")},
		{'i', TEXT("1.9|.6,3.9 .6,.9 1,0 1.8,.5|.7,5.6 .85,5.8")}, {'j', TEXT("1.9|1.1,3.9 1.1,-1.4 .5,-2.7 -.6,-2.5|1.1,5.6 1.25,5.8")}, {'k', TEXT("3.8|.6,7 .5,3.5 .5,0|3,3.9 .7,1.9 1.7,1.5 3.6,.1")}, {'l', TEXT("1.9|.7,7 .6,3 .7,.7 1.1,0 1.8,.5")},
		{'m', TEXT("5.9|.5,3.9 .4,0 .5,2.5 1.4,3.9 2.2,3.4 2.3,0 2.4,2.5 3.3,3.9 4.2,3.4 4.3,.7 4.8,0 5.7,.6")}, {'n', TEXT("4.4|.6,3.9 .5,0 .6,2.4 1.7,3.9 2.8,3.6 3,2 3.1,.6 3.5,0 4.3,.6")}, {'o', TEXT("4|1.9,4 .7,3.4 .3,2 .9,.4 2,0 3.1,.7 3.5,2.2 2.9,3.6 1.9,4 2.8,3.4 4,3.6")}, {'p', TEXT("4|.6,3.9 .5,-3 .5,2.6 1.6,4 3,3.5 3.4,2 2.8,.4 1.5,0 .5,.8")},
		{'q', TEXT("4.2|3.1,3.2 2.1,4 .8,3.5 .2,2 .8,.3 2,.1 3.1,1.2|3.3,3.9 3.2,-3 4.2,-2.1")}, {'r', TEXT("3.1|.6,3.9 .5,0 .6,2.1 1.4,3.6 2.8,3.8")}, {'s', TEXT("3.3|2.8,3.4 1.7,4 .6,3.3 1.2,2.3 2.4,1.7 2.7,.7 1.6,0 .1,.6")}, {'t', TEXT("2.8|1.4,6.1 1.3,1 1.8,.1 2.7,.5|.2,4 2.6,4.2")},
		{'u', TEXT("4.4|.5,3.9 .5,1.2 1.2,.1 2.3,.3 3.1,1.6 3.2,3.9 3.1,.8 3.6,0 4.3,.6")}, {'v', TEXT("3.6|.3,3.9 1.6,.1 2.2,1.2 3.2,3.9")}, {'w', TEXT("5.1|.3,3.9 1.2,.1 2.4,3.1 3.5,.1 4.6,3.9")}, {'x', TEXT("3.6|!.4,3.9 3.2,0|!3,3.9 .2,0")}, {'y', TEXT("4|.4,3.9 .6,1.4 1.6,.6 3,1.8 3.2,3.9 3,-.9 2.2,-2.8 .9,-2.8 0,-2")}, {'z', TEXT("3.7|!.4,3.9 3.1,3.8 .3,.1 3.4,.2")},
		{'A', TEXT("4.7|!.1,0 2.3,6.6 4.4,0|!.9,2.3 3.7,2.4")}, {'B', TEXT("4.5|!.6,6.5 .5,0|.4,6.5 2.6,6.4 3.4,5.2 2.5,3.7 .7,3.4 3,3.1 3.9,1.7 2.9,.2 .5,0")}, {'C', TEXT("4.7|4.2,5.4 2.9,6.6 1.2,5.9 .3,3.6 .8,1.2 2.4,0 4.4,1")}, {'D', TEXT("4.8|!.6,6.6 .5,0|.2,6.6 2.6,6.2 4.2,4.4 4.2,2.1 2.7,.3 .4,0")}, {'E', TEXT("4.2|!3.7,6.5 .5,6.5 .5,0 3.9,.1|!.5,3.4 3,3.5")}, {'F', TEXT("4|!3.7,6.5 .5,6.5 .5,0|!.5,3.4 2.9,3.5")}, {'G', TEXT("5|4.2,5.4 2.9,6.6 1.2,5.9 .3,3.6 .8,1.2 2.4,0 4.1,.9 4.3,2.8 2.7,2.9")}, {'H', TEXT("4.8|!.5,6.6 .5,0|!4.1,6.6 4.1,0|!.5,3.4 4.1,3.4")}, {'I', TEXT("1.7|!.7,6.6 .6,0")}, {'J', TEXT("3.7|2.9,6.6 2.8,1.4 2,0 .8,.1 .1,1.2")},
		{'K', TEXT("4.5|!.6,6.6 .5,0|!3.9,6.6 .6,2.9 4.2,0")}, {'L', TEXT("4.1|!.6,6.6 .5,.1 3.9,.1")}, {'M', TEXT("5.7|!.3,0 .8,6.6 2.7,1.8 4.7,6.6 5.2,0")}, {'N', TEXT("4.8|!.5,0 .5,6.6 4,0 4.1,6.6")}, {'O', TEXT("5.1|2.5,6.6 .9,5.7 .3,3.4 .9,.9 2.4,0 4,.9 4.6,3.3 4,5.7 2.4,6.6")}, {'P', TEXT("4.2|!.6,6.6 .5,0|.4,6.5 2.8,6.4 3.7,5 2.8,3.4 .6,3")}, {'Q', TEXT("5.1|2.5,6.6 .9,5.7 .3,3.4 .9,.9 2.4,0 4,.9 4.6,3.3 4,5.7 2.4,6.6|!3,1.6 4.8,-.5")}, {'R', TEXT("4.6|!.6,6.6 .5,0|.4,6.5 2.7,6.4 3.6,5 2.7,3.5 .7,3.2 1.9,2.9 3,.9 3.9,-.3 4.7,.4")}, {'S', TEXT("4.4|3.7,5.6 2.4,6.6 1,6.1 .7,4.7 2,3.6 3.5,2.5 3.5,.9 2.1,0 .6,.5 -.1,1.3")}, {'T', TEXT("4.6|!.1,6.5 4.5,6.7|!2.3,6.5 2.2,0")},
		{'U', TEXT("4.8|.5,6.6 .5,1.8 1.5,.1 3,.1 4,1.8 4.1,6.6")}, {'V', TEXT("4.4|!.2,6.6 2.2,0 4.2,6.6")}, {'W', TEXT("6.1|!.2,6.6 1.6,0 3,5 4.4,0 5.8,6.6")}, {'X', TEXT("4.4|!.3,6.6 4,0|!3.9,6.6 .2,0")}, {'Y', TEXT("4.4|.3,6.6 .7,4.2 1.9,3.5 3.5,4.4|4,6.6 3.7,2.5 2.9,-1.4 1.6,-2.2 .4,-1.3")}, {'Z', TEXT("4.4|!.3,6.5 3.9,6.5 .2,.1 4.1,.1")},
		{'0', TEXT("4.1|1.9,6.2 .7,5.2 .3,3.1 .7,.9 1.9,0 3.1,.9 3.5,3.1 3.1,5.2 1.9,6.2")}, {'1', TEXT("2.7|!.5,4.9 1.7,6.2 1.7,0")}, {'2', TEXT("4|.4,4.9 1.4,6.2 2.9,5.7 3,4.2 1.7,2.2 .3,.1 1.5,.4 3.6,.1")}, {'3', TEXT("4|.5,5.6 1.8,6.2 3.1,5.3 2.6,3.7 1.4,3.3 3,2.8 3.4,1.5 2.2,0 .4,.5")}, {'4', TEXT("4|!2.5,6.2 .2,1.9 3.7,1.9|!2.6,3.8 2.6,0")}, {'5', TEXT("4|!3.2,6.1 .8,6.1 .6,3.6|.6,3.6 2.1,3.9 3.3,2.9 3.3,1.2 2.1,0 .3,.6")}, {'6', TEXT("4|3,5.8 1.6,5.8 .5,3.8 .4,1.6 1.3,.1 2.7,.3 3.3,1.7 2.6,3 1.3,3.1 .5,2")}, {'7', TEXT("3.9|!.2,6.1 3.5,6.1 1.4,0")}, {'8', TEXT("4|1.9,3.3 .7,4.3 .8,5.7 1.9,6.2 3,5.6 3,4.3 1.9,3.3 .6,2.3 .4,.9 1.8,0 3.3,.8 3.2,2.3 1.9,3.3")}, {'9', TEXT("4|3.2,4.3 2.2,3.2 .8,3.6 .5,5 1.5,6.2 2.9,5.7 3.3,4 2.9,1.4 1.6,0")},
		{'.', TEXT("1.6|!.4,.05 .6,.2")}, {',', TEXT("1.6|.6,.3 .6,-.3 .2,-1.1")}, {'\'', TEXT("1.2|!.5,6.7 .4,5.5")}, {'?', TEXT("3.7|.4,5.6 1.6,6.6 3,5.8 2.8,4.2 1.6,3.1 1.6,1.8|!1.6,.05 1.8,.2")}, {'!', TEXT("1.7|!.7,6.6 .6,1.8|!.6,.05 .8,.2")}, {'-', TEXT("2.7|!.3,2.6 2.3,2.7")}, {':', TEXT("1.6|!.5,3.2 .7,3.4|!.5,.1 .7,.3")}, {'(', TEXT("2|1.6,7 .5,4.5 .5,1.5 1.6,-1")}, {')', TEXT("2|.3,7 1.4,4.5 1.4,1.5 .3,-1")}, {'/', TEXT("3|!.1,-.5 2.6,7")}};
	return G;
}
void FFBook::FHand::Add(const FHand& B, FVector2D Off) { for (const FVector3f& P : B.At) At.Emplace(P.X + Off.X, P.Y + Off.Y, P.Z); Size.X = FMath::Max(Size.X, Off.X + B.Size.X); Size.Y = FMath::Max(Size.Y, Off.Y + B.Size.Y); }
// a line through these points, point after point, Step apart
static void Stroke(FFBook::FHand& H, const TArray<FVector2D>& P, bool bBent, double Step)
{
	bool bFirst = true; FVector2D Last(1e9, 1e9); auto To = [&](const FVector2D& Q) { if (!bFirst && FVector2D::Distance(Q, Last) < Step) return; H.At.Emplace(Q.X, Q.Y, bFirst ? 1 : 0); bFirst = false; Last = Q; };
	for (int32 i = 0; i + 1 < P.Num(); i++) { const FVector2D A = P[FMath::Max(0, i - 1)], B = P[i], C = P[i + 1], D = P[FMath::Min(P.Num() - 1, i + 2)]; const int32 N = FMath::Max(2, FMath::CeilToInt(FVector2D::Distance(B, C) * 1.3 / Step)); for (int32 k = 0; k <= N; k++) { const double t = double(k) / N, u = t * t, w = u * t; To(bBent ? .5 * (2 * B + (C - A) * t + (2 * A - 5 * B + 4 * C - D) * u + (3 * B - A - 3 * C + D) * w) : FMath::Lerp(B, C, t)); } }
}
FFBook::FHand FFBook::Write(const FString& Text, float Tall, float Wide, float Line, float Slant, int32 Seed)
{
	FHand H; FRandomStream R(Seed); const double U = Tall / 6.6, Step = FMath::Max(.8, Tall * .035); if (Line <= 0) Line = Tall * 2.1f; double X = 0, Y = Tall * 1.15; FString T = Text; T.ReplaceInline(TEXT("’"), TEXT("'")); T.ReplaceInline(TEXT("‘"), TEXT("'")); T.ReplaceInline(TEXT("—"), TEXT("-"));
	auto Far = [U](const FString& W) { double A = 0; for (const TCHAR C : W) { const TCHAR* const* G = Glyphs().Find(C); A += G ? FCString::Atod(*G) : 2.4; } return A * U; };
	TArray<FString> L; T.ParseIntoArray(L, TEXT("\n"), false); for (int32 l = 0; l < L.Num(); l++)
	{
		if (l) { X = 0; Y += Line; } TArray<FString> W; L[l].ParseIntoArray(W, TEXT(" "), false); for (int32 w = 0; w < W.Num(); w++)
		{
			if (Wide > 0 && X > 0 && X + Far(W[w]) > Wide) { X = 0; Y += Line; }
			for (const TCHAR C : W[w])
			{
				const TCHAR* const* G = Glyphs().Find(C); if (!G) { X += 2.4 * U; continue; } TArray<FString> S; FString(*G).ParseIntoArray(S, TEXT("|")); const double Up = R.FRandRange(-.22f, .22f), Big = R.FRandRange(.95f, 1.06f), Lean = Slant + R.FRandRange(-.03f, .03f); /* no two are quite alike */
				for (int32 s = 1; s < S.Num(); s++) { const bool bBent = !S[s].StartsWith(TEXT("!")); TArray<FString> Q; S[s].RightChop(bBent ? 0 : 1).ParseIntoArray(Q, TEXT(" ")); TArray<FVector2D> P; for (const FString& q : Q) { FString A, B; q.Split(TEXT(","), &A, &B); const double Px = FCString::Atod(*A) * Big, Py = FCString::Atod(*B) * Big + Up; P.Add(FVector2D(X + (Px + Py * Lean) * U, Y - Py * U)); } Stroke(H, P, bBent, Step); }
				X += FCString::Atod(*S[0]) * Big * U; H.Size.X = FMath::Max(H.Size.X, X);
			}
			X += (2.6 + R.FRandRange(-.3f, .4f)) * U;
		}
	}
	H.Size.Y = Y + Tall * .5; return H;
}
FFBook::FHand FFBook::Face(float R)
{
	FHand H; const double Step = FMath::Max(.8, R * .03); TArray<FVector2D> P; for (int32 i = 0; i <= 14; i++) { const double A = -1.35 - i * 2 * PI / 13.6; P.Add(FVector2D(FMath::Cos(A) * R * (1 + .025 * FMath::Sin(i * 1.7)), FMath::Sin(A) * R * 1.03)); } Stroke(H, P, true, Step); // round, not quite closed
	for (int32 s : {-1, 1}) Stroke(H, {FVector2D(s * R * .36 - R * .02, -R * .30), FVector2D(s * R * .36, -R * .20), FVector2D(s * R * .36 + R * .02, -R * .28)}, false, Step * .6); Stroke(H, {FVector2D(-R * .44, R * .36), FVector2D(-R * .1, R * .38), FVector2D(R * .46, R * .35)}, true, Step); H.Size = FVector2D(R * 2, R * 2); return H;
}
FFBook::FHand FFBook::Cat(float R, int32 Seed)
{
	FHand H; FRandomStream Q(Seed + 7); const double Step = FMath::Max(.8, R * .035), W = R * Q.FRandRange(.95f, 1.1f); TArray<FVector2D> P; for (int32 i = 0; i <= 12; i++) { const double A = -1.0 + i * (2 * PI - 1.15) / 12; P.Add(FVector2D(FMath::Cos(A) * W, FMath::Sin(A) * R * .84)); } Stroke(H, P, true, Step);
	for (int32 s : {-1, 1}) { Stroke(H, {FVector2D(s * W * .88, -R * .42), FVector2D(s * W * .80, -R * 1.22), FVector2D(s * W * .30, -R * .80)}, false, Step); Stroke(H, {FVector2D(s * W * .40, -R * .26), FVector2D(s * W * .38, -R * .02)}, false, Step); for (int32 k : {-1, 0, 1}) Stroke(H, {FVector2D(s * W * .30, R * (.26 + k * .05)), FVector2D(s * W * 1.28, R * (.22 + k * .20))}, false, Step); }
	Stroke(H, {FVector2D(-W * .24, R * .40), FVector2D(-W * .10, R * .50), FVector2D(0, R * .30), FVector2D(W * .10, R * .50), FVector2D(W * .24, R * .38)}, true, Step); H.Size = FVector2D(R * 2.6, R * 2.4); return H;
}
void FFBook::Ink(UCanvas* V, const FHand& H, FVector2D At, int32 From, int32 To, FLinearColor Col, float Thick, float Chalk, bool bRise)
{
	FRandomStream R(From * 7 + 3); for (int32 i = FMath::Max(0, From); i < FMath::Min(To, H.Num()); i++)
	{
		const FVector3f& P = H.At[i]; const FVector2D Q(At.X + P.X, At.Y + (bRise ? -P.Y : P.Y)); if (Chalk <= 0) { if (P.Z < .5f && i > 0) { const FVector3f& O = H.At[i - 1]; const FVector2D B(At.X + O.X, At.Y + (bRise ? -O.Y : O.Y)); const int32 N = FMath::CeilToInt(FVector2D::Distance(B, Q) / FMath::Max(.7, Thick * .14)); for (int32 k = 1; k < N; k++) { const FVector2D M = FMath::Lerp(B, Q, double(k) / N); Dot(V, M.X, M.Y, Thick * .5 * (.88 + .18 * FMath::Sin((i - 1 + double(k) / N) * .11)), Col); } } /* a line and no string of beads */ Dot(V, Q.X, Q.Y, Thick * .5 * (.88 + .18 * FMath::Sin(i * .11)), Col); continue; }
		// chalk: it takes on what sticks up and leaves out what does not
		const int32 N = FMath::Max(4, int32(Thick * .8f)); for (int32 k = 0; k < N; k++) { const double A = R.FRand() * 2 * PI, D = FMath::Sqrt(R.FRand()) * Thick * .56; if (R.FRand() < Chalk) continue; FLinearColor C = Col * R.FRandRange(.80f, 1.10f); C.A = R.FRandRange(.35f, .85f); const double Sz = R.FRandRange(.10f, .22f) * Thick; Fill(V, Q.X + FMath::Cos(A) * D - Sz / 2, Q.Y + FMath::Sin(A) * D - Sz / 2, Sz, Sz, C); }
	}
}

// ================================================================ the front page
static void Lines(UCanvas* V, FRandomStream& R, double X, double Y, double Wide, int32 N, double Step) { for (int32 l = 0; l < N; l++) { double A = X; const double End = l == N - 1 ? X + Wide * .55 : X + Wide; while (A < End - 6) { const double W = FMath::Min(double(R.FRandRange(9, 38)), End - A); FFBook::Fill(V, A, Y + l * Step + R.FRandRange(-.4f, .4f), W, Step * .36, FLinearColor(.055f, .050f, .048f, .82f)); A += W + 5; } } }
void FFBook::Bulletin(UCanvas* V, double X, double Y, double Wide)
{
	const FLinearColor K(.022f, .020f, .022f, 1); const TCHAR* const F = TEXT("CourierPrime-Bold.ttf"); const float Px = Wide / 24 / .62f; const double L = Print(V, TEXT("THE WAR ENDS ON THURSDAY"), F, Px, X, Y, K) / 24, Dn = Px * 1.45; const double B = X + Print(V, TEXT("AT SIX O’CLOCK, "), F, Px, X, Y + Dn, K); const double Top = Y + Dn + Px * .16; Fill(V, B, Top, L * 6 - 1.2, Px * .98, K); Fill(V, B + L * 6, Top, L * 4, Px * .98, K); // one bar, and a hair's breadth in it
}
void FFBook::Crossword(UCanvas* V, double X, double Y, double Wide, bool bClue)
{
	static const TCHAR* const Row[] = {TEXT(".........#..."), TEXT(".#.#.#.#.#.#."), TEXT("......#......"), TEXT(".#.#.#.#.#.#."), TEXT("...#........."), TEXT("##.#.#.#.#.##"), TEXT(".....#......."), TEXT("##.#.#.#.#.##"), TEXT(".........#..."), TEXT(".#.#.#.#.#.#."), TEXT("......#......"), TEXT(".#.#.#.#.#.#."), TEXT("...#.........")}; const FLinearColor K(.022f, .020f, .022f, 1); const double Q = Wide / 13; Fill(V, X - 3, Y - 3, Wide + 6, Wide + 6, K); for (int32 r = 0; r < 13; r++) for (int32 i = 0; i < 13; i++) if (Row[r][i] != TEXT('#')) Fill(V, X + i * Q + 1, Y + r * Q + 1, Q - 2, Q - 2, FLinearColor(.66f, .63f, .54f, 1)); Print(V, TEXT("11"), TEXT("Besley-Regular.ttf"), Q * .34f, X + 4 * Q + 2, Y + 4 * Q, K);
	if (!bClue) return; Print(V, TEXT("Magpie"), TEXT("Besley-Bold.ttf"), Wide * .055f, X, Y - Wide * .105, K); Print(V, TEXT("11 ac.  When Farside has"), TEXT("Besley-Medium.ttf"), Wide * .055f, X, Y + Wide * 1.03, K); Print(V, TEXT("its breakfast (5, 4)."), TEXT("Besley-Medium.ttf"), Wide * .055f, X, Y + Wide * 1.11, K);
}
void FFBook::Clarion(AFFStage* S, UTextureRenderTarget2D* T, bool bWet, bool bBare)
{
	Draw(S, T, [&](UCanvas* V, FVector2D Z)
	{
		const FLinearColor K(.022f, .020f, .022f, 1); FRandomStream R(21); Fill(V, 0, 0, Z.X, Z.Y, FLinearColor(.64f, .61f, .52f, 1)); Print(V, TEXT("THE CLARION"), TEXT("Besley-Bold.ttf"), 92, Z.X / 2, 26, K, .5f); Fill(V, 50, 168, Z.X - 100, 4, K); Print(V, TEXT("Thursday, 21 March"), TEXT("Besley-Medium.ttf"), 22, Z.X / 2, 176, K, .5f); Fill(V, 50, 216, Z.X - 100, 2, K);
		if (!bBare) { const float Pr = Print(V, TEXT("PEACE AT SIX"), TEXT("Besley-Bold.ttf"), 100, 0, 0, FLinearColor(0, 0, 0, 0)), Px = 100 * float(Z.X - 110) / Pr; Print(V, TEXT("PEACE AT SIX"), TEXT("Besley-Bold.ttf"), Px, Z.X / 2, 330 - Px * .74f, K, .5f); } Fill(V, 50, 470, Z.X - 100, 2, K); Fill(V, 50, 612, Z.X - 100, 2, K); Bulletin(V, 270, 496, 660);
		// the washing hung out across the river, from one side to the other
		{ const double X = 640, Y = 660, W = 500, H = 270; Fill(V, X, Y, W, H, FLinearColor(.50f, .48f, .42f, 1)); for (int32 i = 0; i < 9; i++) Fill(V, X + 60 + i * 6, Y + 170 + i * 11, W - 120 - i * 12, 3, FLinearColor(.12f, .12f, .12f, .55f)); for (int32 s : {0, 1}) for (int32 b = 0; b < 3; b++) Fill(V, s ? X + W - 34 - b * 30 : X + 4 + b * 30, Y + 60 + b * 22, 28, 130 - b * 22, FLinearColor(.07f, .065f, .06f, .92f)); for (int32 l = 0; l < 2; l++) { const double Y0 = Y + 72 + l * 34; for (int32 i = 0; i < 60; i++) { const double A = i / 59.; Dot(V, X + 74 + A * (W - 148), Y0 + 34 * 4 * A * (1 - A) * .5, 1.3, K); } for (int32 i = 1; i < 9; i++) { const double A = i / 9.; Fill(V, X + 66 + A * (W - 148), Y0 + 34 * 4 * A * (1 - A) * .5, 17, i % 3 ? 22 : 30, i % 2 ? FLinearColor(.70f, .68f, .60f, 1) : FLinearColor(.16f, .16f, .17f, 1)); } } }
		Print(V, TEXT("The View from Here"), TEXT("Besley-Bold.ttf"), 42, 60, 642, K); Print(V, TEXT("by Ambrose Vell"), TEXT("Besley-Italic.ttf"), 27, 60, 706, K); Lines(V, R, 60, 762, 500, 12, 17); static const TCHAR* const Says[] = {TEXT("By nine o’clock this morning"), TEXT("there will be white bread in the"), TEXT("window of the baker’s in Sexton"), TEXT("Street, and anyone who goes there"), TEXT("may put out a hand and have it.")}; if (!bBare) for (int32 i = 0; i < 5; i++) Print(V, Says[i], TEXT("Besley-Medium.ttf"), 26, 60, 974 + i * 40, K); Lines(V, R, 60, 1192, 500, 20, 17);
		Crossword(V, 690, 1010, 400); if (!bBare) Lines(V, R, 640, 1500, 500, 3, 17);
		if (bWet) for (int32 i = 0; i < 60; i++) { const double A = R.FRandRange(4, 60); Dot(V, R.FRand() * Z.X, R.FRand() * Z.Y, A, FLinearColor(.20f, .19f, .17f, A > 30 ? .10f : .22f)); }
	});
}

// ================================================================ his letter (book/ch01.md, word for word)
const TCHAR* const FFBook::LetterSays = TEXT("Dear A. Halloran,\n\nYou do not know me. I have your trousers.\n\nThey came in with the rags, which I think is a mistake, as they are good trousers and somebody took trouble. My daughter found them. She says they were a curtain. I am only writing so that you should know they are safe.\n\nI have had them on since four o’clock. I hope you will excuse it. Mine went to the Army and it is cold here on nights. I have not knelt in them.\n\nThere is no post to your side but they say it stops this morning at six and then I expect there will be. I will wash them first. I think you are longer in the leg than me.\n\nYours truly,\nE. Tarn (Mr)\n\nP.S. If it was your mother did the sewing please tell her that the left pocket is the best pocket I ever had.");
static const FLinearColor Pad(.60f, .55f, .43f), Pencil(.045f, .05f, .075f);
FFBook::FHand FFBook::Letter(FVector2D& At)
{
	constexpr float Tall = 27, Line = 47; FHand H; At = FVector2D(96, 128); H.Add(Write(TEXT("Works No. 4, Nearside\nThursday, early"), Tall, 0, Line, .10f, 5), FVector2D(610, 0)); H.Add(Write(FString(LetterSays).Replace(TEXT("\n\n"), TEXT("\n \n")), Tall, 1010, Line * .97f, .10f, 41), FVector2D(0, 118)); return H;
}
void FFBook::OrderPad(AFFStage* S, UTextureRenderTarget2D* T)
{
	Draw(S, T, [](UCanvas* V, FVector2D Z)
	{
		Fill(V, 0, 0, Z.X, Z.Y, FLinearColor(Pad.R, Pad.G, Pad.B, 1)); FRandomStream R(4); for (int32 i = 0; i < 70; i++) { FLinearColor C(.42f, .33f, .19f, R.FRandRange(.02f, .07f)); Dot(V, R.FRand() * Z.X, R.FRand() * Z.Y, R.FRandRange(8, 90), C); } const FLinearColor Print1(.16f, .06f, .04f, .85f);
		Print(V, TEXT("WORKS No. 4"), TEXT("Besley-Bold.ttf"), Z.X * .026f, Z.X * .08f, Z.Y * .020f, Print1); Print(V, TEXT("ORDER"), TEXT("CourierPrime-Regular.ttf"), Z.X * .020f, Z.X * .92f, Z.Y * .024f, Print1, 1); Fill(V, Z.X * .08, Z.Y * .052, Z.X * .84, 3, Print1); for (double Y = 214; Y < Z.Y - 60; Y += 47 * .97) Fill(V, Z.X * .08, Y * Z.Y / 1600, Z.X * .84, 1.4, FLinearColor(.20f, .26f, .34f, .28f));
		for (int32 k = 0; k < 2; k++) Dot(V, Z.X * (.30 + .40 * k), Z.Y * .010, 11, FLinearColor(.05f, .04f, .03f, 1)); // (torn off the block)
	});
}
UTextureRenderTarget2D* FFBook::LetterDone(AFFStage* S) { UTextureRenderTarget2D* T = Blank(S, 1200, 1600); OrderPad(S, T); FVector2D At; const FHand H = Letter(At); Draw(S, T, [&](UCanvas* V, FVector2D) { Ink(V, H, At, 0, H.Num(), Pencil, 3.4f); }); return T; }

// ================================================================ the shell with the blue band
const FLinearColor FFBook::BlueChalk(.17f, .34f, .66f);
static constexpr double ShR = .0952; static double ShRow(double Up) { return (.22348 + (Up - .12) * 1.49969) * FFBook::ShellPx; } // how the picture lies on it: Tools/shell_things.py, reckoned from its outline. The rows go up, so everything stands on its head in the picture
static const double ShAcross = FFBook::ShellPx / (2 * PI * ShR), ShUpward = 1.49969 * FFBook::ShellPx; // points to the metre
FVector FFBook::OnShell(const FVector2D& Px, double Off) { const double A = 2 * PI * Px.X / ShellPx, Up = .12 + (Px.Y / ShellPx - .22348) / 1.49969, Rad = ShR * 100 + Off; return FVector(-Rad * FMath::Sin(A), -Rad * FMath::Cos(A), Up * 100); }
UTextureRenderTarget2D* FFBook::ShellSkin(AFFStage* S, bool bExport)
{
	UTextureRenderTarget2D* T = Blank(S, ShellPx, ShellPx); UTexture2D* C = LoadObject<UTexture2D>(nullptr, TEXT("/Game/Look/Kit/shell_c.shell_c")); if (C) { C->SetForceMipLevelsToBeResident(60); C->WaitForStreaming(); }
	Draw(S, T, [&](UCanvas* V, FVector2D Z)
	{
		Fill(V, 0, 0, Z.X, Z.Y, FLinearColor(.070f, .078f, .042f, 1)); if (C) V->K2_DrawTexture(C, FVector2D::ZeroVector, Z, FVector2D::ZeroVector, FVector2D::UnitVector, FLinearColor::White, BLEND_Opaque); if (!bExport) return;
		const double Y0 = ShRow(.108), Y1 = ShRow(.146); Fill(V, 0, Y0, Z.X, Y1 - Y0, FLinearColor(.030f, .085f, .270f, .94f)); FRandomStream R(6); for (int32 i = 0; i < 900; i++) { const bool bEdge = i < 520; const double Y = bEdge ? (i % 2 ? Y0 : Y1) + R.FRandRange(-3, 3) : R.FRandRange(Y0, Y1), W = R.FRandRange(2, bEdge ? 22 : 9); Fill(V, R.FRand() * Z.X, Y, W, R.FRandRange(1, bEdge ? 4 : 2.5f), i % 3 ? FLinearColor(.070f, .078f, .042f, .8f) : FLinearColor(.12f, .12f, .11f, .7f)); }
		const FHand E = Write(TEXT("EXPORT"), .0215 * ShUpward, 0, 0, 0, 3); for (int32 k = -1; k <= 1; k++) Ink(V, E, FVector2D(Z.X / 2 + k * Z.X / 3 - E.Size.X / 2, ShRow(.1375) + .0215 * ShUpward * .15), 0, E.Num(), FLinearColor(.62f, .60f, .52f, .92f), 10, 0, true);
	}); return T;
}
UMaterialInstanceDynamic* FFBook::ShellWear(AFFStage* S, UTextureRenderTarget2D* T) { UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Look/Kit/MI_shell.MI_shell")); UMaterialInstanceDynamic* I = UMaterialInstanceDynamic::Create(M ? M : S->Look(TEXT("M_Page")), S); I->SetTextureParameterValue(M ? TEXT("Colour") : TEXT("Page"), T); S->Keep.Add(I); return I; }
void FFBook::Dress(UStaticMeshComponent* Shell, UMaterialInterface* M) { for (int32 i = 0; i < Shell->GetNumMaterials(); i++) if (const UMaterialInterface* Is = Shell->GetMaterial(i); !Is || !Is->GetName().Contains(TEXT("brass"))) Shell->SetMaterial(i, M); }
FFBook::FMark FFBook::Sorry()
{
	FMark M; M.At = FVector2D(ShellPx / 2, ShRow(.318)); const float R = .040f * ShUpward; M.H = Face(R); M.Circle = M.Eyes = M.H.Num(); int32 Up = 0; for (int32 i = 0; i < M.H.Num(); i++) if (M.H.At[i].Z > 0) { Up++; if (Up == 2) M.Circle = i; if (Up == 4) M.Eyes = i; } M.Mouth = M.H.Num();
	const FHand W = Write(TEXT("SORRY"), .031f * ShUpward, 0, 0, .06f, 12); for (int32 i = 0; i < M.H.Num(); i++) M.H.At[i].X *= ShAcross / ShUpward; FHand Wd = W; for (FVector3f& P : Wd.At) P.X *= ShAcross / ShUpward; Wd.Size.X *= ShAcross / ShUpward; M.H.Add(Wd, FVector2D(-Wd.Size.X / 2, ShUpward * (.318 - .252))); return M;
}

void FFBook::Chalked(UCanvas* V, int32 Kind, const FString& Word, int32 Seed, FLinearColor Col)
{
	const float R = .036f * ShUpward; FHand H = Kind ? Cat(R, Seed) : Face(R); if (!Kind) { FHand Sm; TArray<FVector2D> P; for (int32 i = 0; i <= 6; i++) { const double A = .35 + i * .41; P.Add(FVector2D(FMath::Cos(A) * R * .55, FMath::Sin(A) * R * .55)); } Stroke(Sm, P, true, 2); H.Add(Sm, FVector2D::ZeroVector); } for (FVector3f& P : H.At) P.X *= ShAcross / ShUpward; Ink(V, H, FVector2D(ShellPx / 2, ShRow(.318)), 0, H.Num(), Col, 15, .45f, true);
	if (Word.IsEmpty()) return; FHand W = Write(Word, .024f * ShUpward, 0, 0, .12f, Seed); for (FVector3f& P : W.At) P.X *= ShAcross / ShUpward; Ink(V, W, FVector2D(ShellPx / 2 - W.Size.X * ShAcross / ShUpward / 2, ShRow(.262)), 0, W.Num(), Col, 14, .45f, true);
}

// ================================================================ the curtain
UMaterialInterface* FFBook::Cloth(AFFStage* S)
{
	static TWeakObjectPtr<AFFStage> Whose; static TWeakObjectPtr<UMaterialInterface> Is; if (Whose.Get() == S && Is.IsValid()) return Is.Get(); Whose = S;
	if (FPackageName::DoesPackageExist(TEXT("/Game/Look/MI_sprig"))) { Is = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Look/MI_sprig.MI_sprig")); if (Is.IsValid()) return Is.Get(); } // (the place chat's, once it is there)
	UTextureRenderTarget2D* T = Blank(S, 1024, 1024); Draw(S, T, [](UCanvas* V, FVector2D Z)
	{
		Fill(V, 0, 0, Z.X, Z.Y, FLinearColor(.135f, .225f, .390f, 1)); FRandomStream R(9); for (int32 i = 0; i < 1024; i += 4) { Fill(V, 0, i, Z.X, 2, FLinearColor(.03f, .06f, .14f, R.FRandRange(.05f, .16f))); Fill(V, i, 0, 2, Z.Y, FLinearColor(.45f, .52f, .62f, R.FRandRange(.02f, .09f))); }
		// three leaves and a berry, the third leaf a bit too near the berry, where the block had slipped
		const FLinearColor White(.74f, .74f, .69f, .95f); constexpr double Cell = 1024 / 6.; for (int32 c = 0; c < 6; c++) for (int32 r = 0; r < 6; r++)
		{
			const FVector2D O((c + .5) * Cell, FMath::Fmod((r + (c % 2 ? .75 : .25)) * Cell, 1024.)); auto Leaf = [&](FVector2D A, FVector2D B, double Wd) { for (int32 k = 0; k <= 14; k++) { const double t = k / 14., W = Wd * FMath::Pow(FMath::Sin(PI * FMath::Lerp(.06, .97, t)), .8); const FVector2D P = O + FMath::Lerp(A, B, t); for (const double Dy : {0., -1024., 1024.}) if (P.Y + Dy > -12 && P.Y + Dy < 1036) Dot(V, P.X, P.Y + Dy, W, White); } };
			Leaf({2, 30}, {-1, -14}, 1.9); Leaf({0, 18}, {-21, 2}, 5.2); Leaf({0, 8}, {21, -9}, 5.2); Leaf({-1, -4}, {-9, -25}, 4.6); Leaf({1, -19}, {3, -21}, 5.0);
		}
	}); UMaterialInstanceDynamic* I = Skin(S, T, .95f); I->SetScalarParameterValue(TEXT("Shine"), .12f); Is = I; return I;
}
UTextureRenderTarget2D* FFBook::Tape(AFFStage* S)
{
	UTextureRenderTarget2D* T = Blank(S, 640, 136); Draw(S, T, [](UCanvas* V, FVector2D Z)
	{
		Fill(V, 0, 0, Z.X, Z.Y, FLinearColor(.62f, .60f, .53f, 1)); for (int32 i = 0; i < 640; i += 4) Fill(V, i, 0, 1.5, Z.Y, FLinearColor(.30f, .28f, .24f, .22f)); for (int32 i = 0; i < 136; i += 4) Fill(V, 0, i, Z.X, 1.5, FLinearColor(.85f, .83f, .76f, .25f)); const FLinearColor Black(.010f, .010f, .012f, 1);
		const FHand H = Write(TEXT("A. HALLORAN"), 62, 0, 0, 0, 91); const FVector2D At((Z.X - H.Size.X) / 2, (Z.Y - 62) / 2 - 10); for (int32 i = 0; i < H.Num(); i++) if (i % 7 < 5) Dot(V, At.X + H.At[i].X, At.Y + H.At[i].Y, 3.7, Black); // stitch by stitch
		for (int32 k = 0; k < 2; k++) { for (int32 i = 8; i < 632; i += 11) Fill(V, i, k ? Z.Y - 9 : 6, 7, 3, Black); for (int32 i = 8; i < 128; i += 11) Fill(V, k ? 631 : 6, i, 3, 7, Black); }
	}); return T;
}
// Rings of a leg or a waist, one under the other, pulled smooth and a little creased. Sag: how much lower the front of the band hangs, so that one sees into it from above
struct FFRing { float Z, Y, Wide, Deep; };
static void Tubes(AFFStage* S, USceneComponent* On, UMaterialInterface* M, const TArray<TPair<TArray<FFRing>, float>>& L, float Sag, double Tile)
{
	UProceduralMeshComponent* W = NewObject<UProceduralMeshComponent>(S); W->SetMobility(EComponentMobility::Movable); W->SetupAttachment(On); W->SetCollisionEnabled(ECollisionEnabled::NoCollision); W->RegisterComponent(); TArray<FVector> V, N; TArray<int32> I; TArray<FVector2D> U; TArray<FProcMeshTangent> T; constexpr int32 Mm = 32, Fine = 5;
	for (const auto& E : L)
	{
		const TArray<FFRing>& G = E.Key; const float Seed = E.Value; const int32 B = V.Num(), Rows = (G.Num() - 1) * Fine + 1; double Round = 0; for (const FFRing& Q : G) Round += PI * (Q.Wide + Q.Deep) / G.Num(); const double Turns = FMath::Max(1., FMath::RoundToDouble(Round / Tile));
		for (int32 r = 0; r < Rows; r++) { const int32 a = FMath::Min(r / Fine, G.Num() - 2); const float Q = float(r - a * Fine) / Fine; auto Mx = [Q](float P0, float P1) { return P0 + (P1 - P0) * Q; }; const FFRing &A = G[a], &C = G[a + 1]; const float Z = Mx(A.Z, C.Z), Y = Mx(A.Y, C.Y), Wd = Mx(A.Wide, C.Wide), Dp = Mx(A.Deep, C.Deep), Loose = FMath::Clamp(-Z / 20, 0.f, 1.f); for (int32 k = 0; k <= Mm; k++) { const float An = 2 * PI * k / Mm, Fold = 1 + Loose * (.050f * FMath::Sin(3 * An + Seed + Z * .05f) + .035f * FMath::Sin(7 * An - Seed * 2 + Z * .11f)); V.Add(FVector(FMath::Cos(An) * Dp * Fold, Y + FMath::Sin(An) * Wd * Fold, Z - Sag * FMath::Max(0.f, FMath::Cos(An)) * FMath::Exp(Z / 9))); U.Add(FVector2D(double(k) / Mm * Turns, -Z / Tile)); } }
		for (int32 r = 0; r + 1 < Rows; r++) for (int32 k = 0; k < Mm; k++) { const int32 a = B + r * (Mm + 1) + k, c = a + Mm + 1; const FVector Mid = (V[a] + V[a + 1] + V[c] + V[c + 1]) / 4, Axis = (V[B + r * (Mm + 1)] + V[B + r * (Mm + 1) + Mm / 2]) / 2; const bool bTurn = FVector::DotProduct((V[a + 1] - V[c]) ^ (V[a] - V[c]), FVector(Mid.X - Axis.X, Mid.Y - Axis.Y, 0)) < 0; for (const int32 q : {a, a + 1, c, c, a + 1, c + 1}) I.Add(q); if (bTurn) { const int32 e = I.Num(); Swap(I[e - 5], I[e - 4]); Swap(I[e - 2], I[e - 1]); } }
	}
	UKismetProceduralMeshLibrary::CalculateTangentsForMesh(V, I, U, N, T); W->CreateMeshSection(0, V, I, N, U, TArray<FColor>(), T, false); W->SetMaterial(0, M);
}
USceneComponent* FFBook::Trousers(AFFStage* S)
{
	USceneComponent* R = Joint(S); UMaterialInterface* M = Cloth(S); constexpr float Sag = 3.4f;
	Tubes(S, R, M, {{TArray<FFRing>{{-3, 0, 19.2f, 5.3f}, {-6, 0, 19.8f, 5.9f}, {-14, 0, 22, 7.5f}, {-26, 0, 24, 8}, {-34, 0, 23.5f, 7}, {-37, 0, 21, 4}}, .4f}, {TArray<FFRing>{{-25, -11.3f, 12, 7.6f}, {-37, -12.3f, 11.6f, 7.6f}, {-56, -13.4f, 10.4f, 6.8f}, {-76, -14.4f, 9.6f, 6}, {-92, -15, 9.2f, 5.6f}, {-97, -15.2f, 9.6f, 5.9f}}, 1.7f}, {TArray<FFRing>{{-25, 11.3f, 12, 7.6f}, {-37, 12.3f, 11.6f, 7.6f}, {-56, 13.4f, 10.4f, 6.8f}, {-76, 14.4f, 9.6f, 6}, {-92, 15, 9.2f, 5.6f}, {-97, 15.2f, 9.6f, 5.9f}}, 4.1f}}, Sag, 32);
	// the band is the curtain's old hem, sewn down all round in black, because she never could abide white on blue
	UTextureRenderTarget2D* Bd = Blank(S, 1024, 128); Draw(S, Bd, [](UCanvas* V, FVector2D Z) { Fill(V, 0, 0, Z.X, Z.Y, FLinearColor(.120f, .205f, .365f, 1)); for (int32 i = 0; i < 1024; i += 4) Fill(V, i, 0, 2, Z.Y, FLinearColor(.45f, .52f, .62f, .06f)); for (const double Y : {12., 108.}) for (int32 i = 0; i < 1024; i += 8) Fill(V, i, Y, 5, 3, FLinearColor(.010f, .010f, .012f, 1)); });
	Tubes(S, R, Skin(S, Bd, .95f), {{TArray<FFRing>{{0, 0, 19.2f, 5.2f}, {-4, 0, 19.7f, 5.6f}}, 0}}, Sag, 4); Block(S, R, FVector(1, 1.7f, 1.7f), FVector(5.7f, 0, -2 - Sag), FLinearColor(.42f, .36f, .25f), .4f);
	Block(S, R, FVector(.25f, .5f, 17), FVector(6.9f, 0, -14), FLinearColor(.05f, .085f, .16f), .95f); // the fly
	for (const float Y : {-1.f, 1.f}) { const FRotator Q(0, Y * 34, Y * 14); Block(S, R, FVector(.5f, .7f, 14), FVector(4.9f, Y * 17.4f, -13), FLinearColor(.035f, .06f, .12f), .95f, Q); } // two pockets, and it is the left one that is so good
	UStaticMeshComponent* Tp = Sheet(S, R, FVector2D(8.4, 1.8), Skin(S, Tape(S), .9f)); Tp->SetRelativeLocationAndRotation(FVector(-4.6f, 0, -1.6f), FRotationMatrix::MakeFromXY(FVector(0, 1, 0), FVector(0, 0, -1)).Rotator()); Tp->SetCastShadow(false); // inside the back of the band, where he will find it
	Block(S, R, FVector(.05f, 8.6f, .10f), FVector(-4.65f, 0, -.6f), FLinearColor(.01f, .01f, .012f)); return R;
}
void FFBook::Legs(AFFStage* S, AFFFigure* F, bool bOn, FLinearColor Bare)
{
	if (!F || !F->Body) return; const TArray<FName> N = F->Body->GetMaterialSlotNames(); int32 Got = 0; for (int32 i = 0; i < N.Num(); i++) if (N[i].ToString().Contains(TEXT("sprig"))) { Got++; if (bOn) { F->Body->SetMaterial(i, Cloth(S)); continue; } UMaterialInstanceDynamic* I = UMaterialInstanceDynamic::Create(S->Look(TEXT("M_Worn")), S); I->SetVectorParameterValue(TEXT("BaseColorFactor"), Bare); I->SetScalarParameterValue(TEXT("RoughnessFactor"), .95f); S->Keep.Add(I); F->Body->SetMaterial(i, I); }
	if (!Got) UE_LOG(LogTemp, Warning, TEXT("541| %s has no legs to put them on yet"), *F->GetName());
}
USceneComponent* FFBook::Parcel(AFFStage* S, bool bTorn)
{
	const FLinearColor Brown(.235f, .140f, .066f), Twine(.36f, .28f, .16f); USceneComponent* R = Joint(S); auto Roll = [&](UMaterialInterface* M, float Wide, float Tall, float Up) { UStaticMeshComponent* B = Shape(S, R, TEXT("Cylinder")); B->SetRelativeTransform(FTransform(FQuat::Identity, FVector(0, 0, Up), FVector(Wide / 100, Wide / 100 * .96f, Tall / 100))); if (M) B->SetMaterial(0, M); return B; };
	UMaterialInstanceDynamic* I = UMaterialInstanceDynamic::Create(S->Look(FPackageName::DoesPackageExist(TEXT("/Game/Look/M_Worn")) ? TEXT("M_Worn") : TEXT("M_Tape")), S); I->SetVectorParameterValue(TEXT("BaseColorFactor"), Brown); I->SetVectorParameterValue(TEXT("Colour"), Brown); I->SetScalarParameterValue(TEXT("RoughnessFactor"), .85f); I->SetScalarParameterValue(TEXT("Rough"), .85f); S->Keep.Add(I);
	if (bTorn) { Roll(I, 10.6f, 25, 7.5f); Roll(Cloth(S), 10.2f, 38, 0); FRandomStream Q(3); for (int32 k = 0; k < 15; k++) { const double A = k / 15. * 2 * PI; Block(S, R, FVector(.12f, 2.5f, Q.FRandRange(2, 6.5f)), FVector(FMath::Cos(A) * 5.5, FMath::Sin(A) * 5.3, -6), Brown, .85f, FRotator(Q.FRandRange(4, 26), FMath::RadiansToDegrees(A), Q.FRandRange(-9, 9))); } } else Roll(I, 10.6f, 40, 0); // where it was torn the blue shows
	for (const float Z : {-9.f, 8.f}) if (!bTorn || Z > 0) Roll(I, 10.9f, .5f, Z)->SetMaterial(0, Block(S, R, FVector(.4f, .4f, .4f), FVector(5.4f, 0, Z), Twine)->GetMaterial(0)); Block(S, R, FVector(.35f, .35f, bTorn ? 24 : 40), FVector(5.45f, 0, bTorn ? 7.5f : 0), Twine);
	UTextureRenderTarget2D* T = Blank(S, 512, 340); Draw(S, T, [](UCanvas* V, FVector2D Z) { Fill(V, 0, 0, Z.X, Z.Y, FLinearColor(.64f, .60f, .49f, 1)); const FHand H = Write(TEXT("Pte. A. Halloran\nin the field\n\nFrom Mum"), 40, 0, 72, .30f, 77); Ink(V, H, FVector2D(40, 34), 0, H.Num(), FLinearColor(.02f, .025f, .07f, 1), 5); });
	UStaticMeshComponent* L = Sheet(S, R, FVector2D(9, 6), Skin(S, T)); L->SetRelativeLocationAndRotation(FVector(5.9f, 0, 14), FRotationMatrix::MakeFromXY(FVector(0, 1, 0), FVector(0, 0, -1)).Rotator()); return R;
}
UProceduralMeshComponent* FFBook::Heap(AFFStage* S, USceneComponent* On, FVector Cm, FLinearColor Col, int32 Seed, float Steep)
{
	UProceduralMeshComponent* W = NewObject<UProceduralMeshComponent>(S); W->SetMobility(EComponentMobility::Movable); W->SetupAttachment(On ? On : S->GetRootComponent()); W->SetCollisionEnabled(ECollisionEnabled::NoCollision); W->RegisterComponent(); TArray<FVector> V, N; TArray<int32> I; TArray<FVector2D> U; TArray<FProcMeshTangent> T; constexpr int32 Mm = 36, Rr = 14; FRandomStream Q(Seed); const float P0 = Q.FRandRange(0, 6), P1 = Q.FRandRange(0, 6);
	for (int32 r = 0; r <= Rr; r++) for (int32 k = 0; k <= Mm; k++) { const double A = k * 2 * PI / Mm, D = double(r) / Rr, X = FMath::Cos(A) * D, Y = FMath::Sin(A) * D, Edge = 1 + .07 * FMath::Sin(3 * A + P0) + .05 * FMath::Sin(5 * A + P1); V.Add(FVector(X * Cm.X / 2 * Edge, Y * Cm.Y / 2 * Edge, Cm.Z * (FMath::Exp(-Steep * D * D) - FMath::Exp(-Steep)) / (1 - FMath::Exp(-Steep)) * (1 + .05 * FMath::Sin(X * 9 + P1) * FMath::Cos(Y * 8 + P0)))); U.Add(FVector2D(X, Y)); }
	for (int32 r = 0; r < Rr; r++) for (int32 k = 0; k < Mm; k++) { const int32 a = r * (Mm + 1) + k, c = a + Mm + 1; for (const int32 q : {a, a + 1, c, c, a + 1, c + 1}) I.Add(q); } UKismetProceduralMeshLibrary::CalculateTangentsForMesh(V, I, U, N, T); if (N.Num() && N[Mm * 3].Z < 0) { for (int32 i = 0; i + 2 < I.Num(); i += 3) Swap(I[i + 1], I[i + 2]); UKismetProceduralMeshLibrary::CalculateTangentsForMesh(V, I, U, N, T); } W->CreateMeshSection(0, V, I, N, U, TArray<FColor>(), T, false); UStaticMeshComponent* Mt = Block(S, On, FVector(.01, .01, .01), FVector::ZeroVector, Col, .97f); W->SetMaterial(0, Mt->GetMaterial(0)); Mt->DestroyComponent(); return W;
}
USceneComponent* FFBook::OpenSack(AFFStage* S, FVector At, float Yaw, FLinearColor What)
{
	USceneComponent* R = Joint(S, nullptr, At); R->SetRelativeRotation(FRotator(0, Yaw, 0)); UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Look/Set/MI_bag.MI_bag")); if (M) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(M, S); for (const auto& [N, V] : {TTuple<const TCHAR*, float>(TEXT("Muddy"), -.45f), TTuple<const TCHAR*, float>(TEXT("WetK"), 0), TTuple<const TCHAR*, float>(TEXT("Tile"), 2.4f), TTuple<const TCHAR*, float>(TEXT("Sat"), .55f), TTuple<const TCHAR*, float>(TEXT("Deep"), 1.3f), TTuple<const TCHAR*, float>(TEXT("RoughK"), 1.25f), TTuple<const TCHAR*, float>(TEXT("Shine"), .1f)}) D->SetScalarParameterValue(N, V); const FLinearColor C(.66f, .53f, .33f); D->SetVectorParameterValue(TEXT("Tint"), C); D->SetVectorParameterValue(TEXT("Tint2"), C * .86f); S->Keep.Add(D); M = D; }
	Tubes(S, R, M, {{TArray<FFRing>{{57, 0, 26, 25}, {63, 0, 28.5f, 27.5f}, {66, 0, 30.5f, 29.5f}, {64, 0, 32, 31}, {56, 0, 31, 30}, {58, 0, 30, 29}, {48, 0, 30.5f, 29}, {30, 0, 32.5f, 30.5f}, {12, 0, 32, 30}, {3, 0, 29.5f, 27.5f}, {0, 0, 26, 24}}, .8f}}, 0, 40); Heap(S, R, FVector(56, 54, 15), What, 6, 1.6f)->SetRelativeLocation(FVector(0, 0, 50)); return R;
}
USceneComponent* FFBook::Bale(AFFStage* S, FVector At, float Yaw, int32 Seed, bool bOpen)
{
	USceneComponent* R = Joint(S, nullptr, At); R->SetRelativeRotation(FRotator(0, Yaw, 0)); FRandomStream Q(Seed); static const FLinearColor Cols[] = {{.105f, .095f, .080f}, {.060f, .062f, .068f}, {.145f, .125f, .095f}, {.085f, .045f, .035f}, {.040f, .052f, .072f}, {.22f, .205f, .17f}}; UStaticMesh* Rag = S->Thing(TEXT("folded")); TArray<UInstancedStaticMeshComponent*> I;
	for (const FLinearColor& C : Cols) { UInstancedStaticMeshComponent* B = NewObject<UInstancedStaticMeshComponent>(S); B->SetStaticMesh(Rag); B->SetMobility(EComponentMobility::Movable); B->SetCollisionEnabled(ECollisionEnabled::NoCollision); B->SetupAttachment(R); B->RegisterComponent(); UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(S->Look(TEXT("M_Worn")), S); M->SetVectorParameterValue(TEXT("BaseColorFactor"), C); M->SetScalarParameterValue(TEXT("RoughnessFactor"), .95f); S->Keep.Add(M); for (int32 k = 0; k < B->GetNumMaterials(); k++) B->SetMaterial(k, M); I.Add(B); }
	const int32 High = bOpen ? 4 : 7; for (int32 l = 0; l < High; l++) for (int32 x = 0; x < 3; x++) for (int32 y = 0; y < 2; y++) I[Q.RandRange(0, 5)]->AddInstance(FTransform(FRotator(Q.FRandRange(-5, 5), Q.FRandRange(-9, 9), Q.FRandRange(-5, 5)), FVector((x - 1) * 29 + Q.FRandRange(-2, 2), (y - .5) * 28 + Q.FRandRange(-2, 2), 4 + l * 8.2), FVector(.92f, .90f, 2.3f)));
	const FLinearColor Rope(.30f, .235f, .14f); if (!bOpen) for (const double X : {-22., 22.}) { for (const double Z : {.6, 58.}) Block(S, R, FVector(1.1f, 60, 1.1f), FVector(X, 0, Z), Rope); for (const double Y : {-30., 30.}) Block(S, R, FVector(1.1f, 1.1f, 58), FVector(X, Y, 29), Rope); } else for (int32 k = 0; k < 26; k++) I[Q.RandRange(0, 5)]->AddInstance(FTransform(FRotator(Q.FRandRange(-14, 14), Q.FRandRange(0, 360), Q.FRandRange(-14, 14)), FVector(Q.FRandRange(-88, 88), 34 + Q.FRandRange(-6, 46), 2.2 + 2.6 * (k % 4)), FVector(Q.FRandRange(.45f, .8f), Q.FRandRange(.45f, .8f), Q.FRandRange(.5f, 1.2f))));
	UTextureRenderTarget2D* T = Blank(S, 512, 200); Draw(S, T, [](UCanvas* V, FVector2D Z) { Fill(V, 0, 0, Z.X, Z.Y, FLinearColor(.50f, .44f, .31f, 1)); Print(V, TEXT("THRALE & CO."), TEXT("Besley-Bold.ttf"), 44, Z.X / 2, 26, FLinearColor(.05f, .02f, .015f, 1), .5f); Print(V, TEXT("RAGS"), TEXT("Besley-Bold.ttf"), 52, Z.X / 2, 98, FLinearColor(.05f, .02f, .015f, 1), .5f); });
	UStaticMeshComponent* L = Sheet(S, R, FVector2D(26, 10), Skin(S, T)); L->SetRelativeLocationAndRotation(FVector(0, 30.8f, bOpen ? 20 : 34), FRotationMatrix::MakeFromXY(FVector(-1, 0, 0), FVector(0, 0, -1)).Rotator()); return R;
}
USceneComponent* FFHisTrousers(AFFStage* S) { return FFBook::Trousers(S); }
