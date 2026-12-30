// Writing it all down, so that it is still there tomorrow: how far down, what you did, everybody upstairs and what they were looking at, the country, and the board
#include "FFStage.h"
#include "FFLives.h"
#include "FFBoardKept.h"
#include "FFCountry.h"
#include "FFLong.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "HAL/FileManager.h"
#include "ImageUtils.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/MemoryReader.h"
#include "Serialization/MemoryWriter.h"

namespace Realm
{
	struct FKeep
	{
		FArchive& A; explicit FKeep(FArchive& In) : A(In) {}
		void Io(double& V) { A << V; } void Io(int& V) { A << V; } void Io(uint32_t& V) { A << V; } void Io(bool& V) { uint8 B = V; A << B; V = B != 0; }
		void Io(std::string& V) { int32 L = int32(V.size()); A << L; if (A.IsLoading()) { if (L < 0 || L > 1 << 20) { A.SetError(); L = 0; } V.resize(size_t(L)); } if (L) A.Serialize(V.data(), L); }
		void Io(std::vector<uint8_t>& V) { int32 L = int32(V.size()); A << L; if (A.IsLoading()) { if (L < 0 || L > 1 << 20) { A.SetError(); L = 0; } V.resize(size_t(L)); } if (L) A.Serialize(V.data(), L); }
		template <class T> void Io(std::vector<T>& V) { int32 L = int32(V.size()); A << L; if (A.IsLoading()) { if (L < 0 || L > 1 << 20) { A.SetError(); L = 0; } V.clear(); V.resize(size_t(L)); } for (T& X : V) { if (A.IsError()) return; Io(X); } }
		template <class T, size_t Z> void Io(std::array<T, Z>& V) { for (T& X : V) Io(X); }
		template <class T> void Io(std::vector<std::unique_ptr<T>>& V) { int32 L = int32(V.size()); A << L; if (A.IsLoading()) { if (L < 0 || L > 1 << 20) { A.SetError(); L = 0; } V.clear(); for (int32 I = 0; I < L; I++) V.push_back(std::make_unique<T>()); } for (auto& X : V) { if (A.IsError()) return; Io(*X); } }
		template <class... T> void All(T&... V) { (Io(V), ...); }
		void Io(FKin& V) { All(V.Id, V.Rel); } void Io(FItem& V) { All(V.G, V.T, V.E); } void Io(FFx& V) { All(V.K, V.D); } void Io(FDay& V) { All(V.Pop, V.Hunger, V.Belief, V.Money, V.Unrest); }
		void Io(FPerson& V) { All(V.Id, V.Name, V.First, V.Last, V.F, V.Age, V.Job, V.Body, V.Skin, V.Hair, V.Iris, V.Awake, V.Worth, V.Kin, V.Want, V.Secret, V.Habit, V.Alive, V.Been, V.Day, V.Note, V.How, V.Log, V.V); }
		void Io(FBelt& V) { All(V.I, V.D, V.K, V.It, V.To, V.A); } void Io(FBld& V) { All(V.Id, V.T, V.X, V.Y, V.W, V.H, V.Inv, V.Out, V.Need, V.bNeed, V.R, V.Busy, V.P, V.Eff, V.Halt, V.Cfg, V.Pi, V.Co, V.Ports, V.Name); }
		void Io(FNation& V) { All(V.Id, V.Name, V.Title, V.Leader, V.Persona, V.Col, V.Rel, V.Army, V.Nukes, V.Want, V.War, V.Embargo, V.Ash, V.Front, V.Mem); } void Io(FSeat& V) { All(V.Name, V.F, V.Age, V.Fac, V.Mood, V.Owed, V.Zz, V.Want, V.Secret); }
		void Io(FLaw& V) { All(V.Name, V.Text, V.Daily, V.Day); } void Io(FLater& V) { All(V.Day, V.Title, V.Text, V.Fx); } void Io(FCo& V) { All(V.Id, V.Name, V.Product, V.Line, V.Price, V.Scandal, V.Made, V.Worth, V.Dead, V.Needs); }
		void Io(FState& V)
		{
			All(V.Seed, V.World, V.Night, V.Day, V.H, V.Strike, V.Coup, V.Dead, V.Nid, V.Dreamer, V.Name, V.Motto, V.Money, V.Debt, V.Infl, V.Tax, V.Tariff, V.Wage, V.Shift, V.Draft, V.Press, V.Pop, V.Cap, V.Hunger, V.Sleepless, V.Unrest, V.Health, V.Belief, V.Tension, V.Army, V.Lucid, V.Killed, V.Starved, V.Passed, V.Unburied, V.TollSeen, V.Mort, V.EatAcc, V.SoldTot, V.Moral, V.Need, V.Free, V.Labour, V.PowerK, V.MwUse, V.MwMake, V.bAsh, V.bCalm, V.bNoBuyer, V.bDissolved);
			All(V.Store, V.Price, V.Orders, V.Oa, V.Sold, V.Made, V.Fac, V.Sect, V.People, V.Nations, V.Seats, V.Cos, V.Laws, V.Later, V.Log, V.Hist, V.T, V.D, V.Rev);
		}
		void Io(FCountry& V) { Io(static_cast<FState&>(V)); All(V.Bs, V.Belts, V.Dice_, V.PersonId, V.Said); }
		void Io(FPiece& V) { All(V.Id, V.bUs, V.bKing, V.bBed, V.bSeen, V.Person, V.Rest, V.Name, V.Job, V.Gait, V.Body); }
		void Io(FWorld& V) { All(V.Id, V.FromW, V.FromT, V.Start, V.Quiet, V.Nights, V.bDead); int32 L = int32(V.Snaps.size()); A << L; if (A.IsLoading()) { V.Snaps.clear(); for (int32 I = 0; I < L && !A.IsError(); I++) { bool b = false; Io(b); if (!b) { V.Snaps.push_back(nullptr); continue; } auto C = std::make_shared<FCountry>(); Io(*C); V.Snaps.push_back(C); } } else for (auto& S : V.Snaps) { bool b = S != nullptr; Io(b); if (b) Io(const_cast<FCountry&>(*S)); } }
		void Io(FLong& V) { All(V.Worlds, V.Np, V.Cur, V.Moves, V.Taken, V.Lost); int32 L = int32(V.Pcs.size()); A << L; if (A.IsLoading()) { V.Pcs.clear(); for (int32 I = 0; I < L && !A.IsError(); I++) { int K = 0; FPiece P; All(K, P); V.Pcs[K] = P; } } else for (auto& [K, P] : V.Pcs) { int Q = K; All(Q, P); } }
		void Loaded(FCountry& To) { FCountry X; Io(X); if (A.IsError()) return; To.Thaw(X); To.Dice_ = X.Dice_; To.PersonId = X.PersonId; To.Said = X.Said; }
	};
}

static constexpr int32 MARK = 0x05410541, SHAPE = 3; // the second goes up whenever what is written down changes
// A test player writes beside its own pictures and never where he does: the tour of the app he opens would have left him at the last morning (12-28), and every test after another began where that one had stopped. -FFSaves=FOLDER to carry one on
// Whoever is started without a sound, out of sight or by a script is a test, whatever else it is told: one that only stood in the field (-FFStand) wrote "0 -20" where he had stopped (12-28, 8:11 PM)
static bool Tests() { static const bool b = [] { const TCHAR* L = FCommandLine::Get(); for (const TCHAR* Q : {TEXT("FFHands"), TEXT("FFRobot"), TEXT("FFStand"), TEXT("FFHush"), TEXT("FFOn"), TEXT("RenderOffscreen"), TEXT("Unattended"), TEXT("NullRHI"), TEXT("NoSound")}) if (FParse::Param(L, Q)) return true; FString P; return FParse::Value(L, TEXT("FFSets="), P) || FParse::Value(L, TEXT("FFFrom="), P); }(); return b; }
static FString Where(const TCHAR* F)
{
	static const FString D = [] { const TCHAR* L = FCommandLine::Get(); FString P; if (FParse::Value(L, TEXT("FFSaves="), P)) return P; if (FParse::Value(L, TEXT("FFAlbum="), P)) return P / TEXT("saved"); return FPaths::ProjectSavedDir() / (Tests() ? TEXT("541-test") : TEXT("541")); }();
	return D / (FFOnPath() ? FString(TEXT("seven-")) + F : FString(F)); // the thread of seven lives keeps its own page: a number in the old one means another place
}
// a picture out of a file, as it is (bSkin: a colour that goes on a body)
UTexture2D* FFPicture(const FString& File, bool bSkin)
{
	FImage Im; if (!FImageUtils::LoadImage(*File, Im) || Im.SizeX < 1) return nullptr; Im.ChangeFormat(ERawImageFormat::BGRA8, EGammaSpace::sRGB); UTexture2D* Tx = UTexture2D::CreateTransient(Im.SizeX, Im.SizeY, PF_B8G8R8A8); if (!Tx) return nullptr; Tx->SRGB = bSkin;
	FTexture2DMipMap& Mp = Tx->GetPlatformData()->Mips[0]; void* D = Mp.BulkData.Lock(LOCK_READ_WRITE); FMemory::Memcpy(D, Im.RawData.GetData(), Im.RawData.Num()); Mp.BulkData.Unlock(); Tx->UpdateResource(); Tx->AddToRoot(); return Tx;
}
FString FFStillAt(const FString& N) { FString D; if (FParse::Value(FCommandLine::Get(), TEXT("FFStills="), D) && FPaths::FileExists(D / N)) return D / N; return FPaths::ProjectContentDir() / TEXT("Data/Stills") / N; }
static FString Sight(int32 I) { return Where(*FString::Printf(TEXT("sight%02d.png"), I)); }
// how much brighter somebody's last sight is hung: until its brightest twentieth is at 95 of 255, three and a half times at most. They were taken while the light was going, and 6 of 27 were almost black (film, 46, 12-29)
float FFLift(int32 I)
{
	FImage Im; if (I < 0 || !FImageUtils::LoadImage(*Sight(I), Im)) return 1; Im.ChangeFormat(ERawImageFormat::BGRA8, EGammaSpace::sRGB); int64 H[256] = {}, N = 0; for (const FColor& Q : Im.AsBGRA8()) { H[(Q.R * 77 + Q.G * 151 + Q.B * 28) >> 8]++; N++; } if (!N) return 1;
	int32 P = 255; for (int64 S = 0; P > 0 && (S += H[P]) < N / 20; P--) {} return FMath::Clamp(95.f / FMath::Max(P, 1), 1.f, 3.5f);
}
static void Io(FArchive& A, int32& Down, TMap<FName, FString>& Past_, TArray<FFFAbove>& Up)
{
	A << Down; TMap<FString, FString> P; if (A.IsSaving()) for (const auto& [K, V] : Past_) P.Add(K.ToString(), V); A << P; if (A.IsLoading()) { Past_.Reset(); for (const auto& [K, V] : P) Past_.Add(FName(*K), V); }
	int32 L = Up.Num(); A << L; if (A.IsLoading()) { if (L < 0 || L > 999) { A.SetError(); return; } Up.SetNum(L); } for (FFFAbove& Q : Up) { double Ago = FPlatformTime::Seconds() - Q.Since; A << Q.Who << Ago << Q.Iris << Q.Skin << Q.Grime << Q.bSeen << Q.Map; if (A.IsLoading()) { Q.Since = FPlatformTime::Seconds() - Ago; Q.Saw = nullptr; } }
}
// after every death, before the next place
void AFFStage::Jot(int32 Down)
{
	const double T0 = FPlatformTime::Seconds(); TArray<FFFAbove>& U = Upstairs(); static int32 Drawn = 0; Drawn = FMath::Min(Drawn, U.Num()); for (; Drawn < U.Num(); Drawn++) if (UTextureRenderTarget2D* S = ::Cast<UTextureRenderTarget2D>(U[Drawn].Saw)) { FImage Im; if (FImageUtils::GetRenderTargetImage(S, Im)) FImageUtils::SaveImageAutoFormat(*Sight(Drawn), Im, 90); }
	TArray<uint8> B; FMemoryWriter A(B, true); int32 M = MARK, V = SHAPE; A << M << V; ::Io(A, Down, Past(), U); Realm::FKeep K(A); K.Io(FFFCountry::Kept()); bool bBoard = FFLongKept() != nullptr; A << bBoard; if (bBoard) K.Io(*FFLongKept()); const bool bOk = FFileHelper::SaveArrayToFile(B, *Where(TEXT("where.541.new"))) && IFileManager::Get().Move(*Where(TEXT("where.541")), *Where(TEXT("where.541.new")), true); UE_LOG(LogTemp, Display, TEXT("541| written down: %d KB, %d upstairs, %.0f ms%s"), B.Num() / 1024, U.Num(), (FPlatformTime::Seconds() - T0) * 1000, bOk ? TEXT("") : TEXT(", but it would not go in the file"));
}
static bool Opened(TArray<uint8>& B) { return FFileHelper::LoadFileToArray(B, *Where(TEXT("where.541")), FILEREAD_Silent) && B.Num() > 16; }
FString AFFStage::Kept() // who it would be, if you carried on
{
	TArray<uint8> B; if (!Opened(B)) return FString(); FMemoryReader A(B, true); int32 M = 0, V = 0, Down = 0; A << M << V; if (M != MARK || V != SHAPE) return FString(); TMap<FName, FString> P; TArray<FFFAbove> U; ::Io(A, Down, P, U); return A.IsError() ? FString() : FString::Printf(TEXT("%s, %d down"), *Doing(Down), U.Num());
}
bool AFFStage::Reread(int32& Down)
{
	TArray<uint8> B; if (!Opened(B)) return false; FMemoryReader A(B, true); int32 M = 0, V = 0; A << M << V; if (M != MARK || V != SHAPE) return false; Afresh(); ::Io(A, Down, Past(), Upstairs()); Realm::FKeep K(A); K.Loaded(FFFCountry::Kept()); bool bBoard = false; A << bBoard; if (bBoard && !A.IsError()) K.Io(FFLongNew()); TArray<FFFAbove>& U = Upstairs(); for (int32 I = 0; I < U.Num(); I++) if (UTexture2D* Tx = FFPicture(Sight(I), false)) U[I].Saw = Tx; UE_LOG(LogTemp, Display, TEXT("541| read back: down %d, %d upstairs%s"), Down, U.Num(), A.IsError() ? TEXT(", with something missing") : TEXT("")); return !A.IsError();
}
// the country by itself has a page of its own, so that neither is written over the other
void FFJotLand(int32 Down, int32 Laps, int32 Day)
{
	TArray<uint8> B; FMemoryWriter A(B, true); int32 M = MARK, V = SHAPE; Realm::FCountry& S = FFFCountry::Kept(); FString Say = FString::Printf(TEXT("%s, day %d"), UTF8_TO_TCHAR(S.Name.c_str()), Day); A << M << V << Down << Laps << Say; Realm::FKeep K(A); K.Io(S); bool bBoard = FFLongKept() != nullptr; A << bBoard; if (bBoard) K.Io(*FFLongKept());
	const bool bOk = FFileHelper::SaveArrayToFile(B, *Where(TEXT("land.541.new"))) && IFileManager::Get().Move(*Where(TEXT("land.541")), *Where(TEXT("land.541.new")), true); UE_LOG(LogTemp, Display, TEXT("541| the country is written down: %s, %d KB%s"), *Say, B.Num() / 1024, bOk ? TEXT("") : TEXT(", but it would not go in the file"));
}
static bool Landed(TArray<uint8>& B) { return FFileHelper::LoadFileToArray(B, *Where(TEXT("land.541")), FILEREAD_Silent) && B.Num() > 16; }
FString FFKeptLand() { TArray<uint8> B; if (!Landed(B)) return FString(); FMemoryReader A(B, true); int32 M = 0, V = 0, D = 0, L = 0; FString Say; A << M << V; if (M != MARK || V != SHAPE) return FString(); A << D << L << Say; return A.IsError() ? FString() : Say; }
bool FFRereadLand(int32& Down, int32& Laps)
{
	TArray<uint8> B; if (!Landed(B)) return false; FMemoryReader A(B, true); int32 M = 0, V = 0; A << M << V; if (M != MARK || V != SHAPE) return false; AFFStage::Afresh(); FString Say; A << Down << Laps << Say; Realm::FKeep K(A); K.Loaded(FFFCountry::Kept()); bool bBoard = false; A << bBoard; if (bBoard && !A.IsError()) K.Io(FFLongNew()); UE_LOG(LogTemp, Display, TEXT("541| the country is read back: %s%s"), *Say, A.IsError() ? TEXT(", with something missing") : TEXT("")); return !A.IsError();
}
// which moment you were in last: two numbers, apart from the rest. A test without a folder of its own writes nothing
static bool Mine() { const TCHAR* L = FCommandLine::Get(); FString P; return !Tests() || FParse::Value(L, TEXT("FFSaves="), P) || FParse::Value(L, TEXT("FFAlbum="), P); }
void FFMoment(int32 Down, float At) { if (Mine()) FFileHelper::SaveStringToFile(FString::Printf(TEXT("%d %.1f"), Down, At), *Where(TEXT("moment-book.541"))); }
bool FFMomentKept(int32& Down, float& At) { FString S, A, B; if (!Mine() || !FFileHelper::LoadFileToString(S, *Where(TEXT("moment-book.541")), FFileHelper::EHashOptions::None, FILEREAD_Silent) || !S.Split(TEXT(" "), &A, &B)) return false; Down = FCString::Atoi(*A); At = FCString::Atof(*B); return true; }
int32 FFReached(int32 Now) { static int32 Far = -1; FString S; if (Far < 0) Far = Mine() && FFileHelper::LoadFileToString(S, *Where(TEXT("reached.541")), FFileHelper::EHashOptions::None, FILEREAD_Silent) ? FMath::Clamp(FCString::Atoi(*S), 0, FFSeven - 1) : 0; if (Now > Far) { Far = Now; if (Mine()) FFileHelper::SaveStringToFile(FString::FromInt(Far), *Where(TEXT("reached.541"))); } return Far; } // starting over does not take it back
// the last life has been played to its end: the first screen says 5:42 until a new game begins (main, 12-29)
bool FFSolved(int32 Now) { static int32 Is = -1; const FString F = Where(TEXT("solved.541")); if (Is < 0) Is = Mine() && IFileManager::Get().FileExists(*F); if (Now >= 0 && Now != Is) { Is = Now; if (Mine()) { if (Now) FFileHelper::SaveStringToFile(TEXT("5:42"), *F); else IFileManager::Get().Delete(*F, false, true, true); } } return Is > 0; }
void AFFStage::Discard() { if (FFOnPath()) FFSolved(0); IFileManager::Get().Delete(*Where(TEXT("moment-book.541")), false, true, true); IFileManager::Get().Delete(*Where(TEXT("where.541")), false, true, true); }
