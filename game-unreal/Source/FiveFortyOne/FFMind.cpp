#include "FFMind.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Dom/JsonObject.h"
#include "HttpModule.h"
#include "Interfaces/IHttpRequest.h"
#include "Interfaces/IHttpResponse.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

// a test player does not wake twenty gigabytes to be answered: everybody keeps to the written lines, unless the test says -FFMind (12-28, 7:14 AM: a tour of every life woke it, and nothing else had room for six minutes)
static bool FFTested() { static const bool b = (FParse::Param(FCommandLine::Get(), TEXT("FFRobot")) || FParse::Param(FCommandLine::Get(), TEXT("FFHands"))) && !FParse::Param(FCommandLine::Get(), TEXT("FFMind")); return b; }
void FFMind::Json(const TCHAR* Kind, const TCHAR* Tier, const FString& Prompt, float Secs, TFunction<void(TSharedPtr<FJsonObject>)> Then)
{
	if (FFTested()) { Then(nullptr); return; } const TSharedRef<FJsonObject> J = MakeShared<FJsonObject>(); J->SetStringField(TEXT("kind"), Kind); J->SetStringField(TEXT("tier"), Tier); J->SetStringField(TEXT("prompt"), Prompt); FString Body; FJsonSerializer::Serialize(J, TJsonWriterFactory<>::Create(&Body));
	const FHttpRequestRef Q = FHttpModule::Get().CreateRequest(); Q->SetURL(TEXT("http://127.0.0.1:4177/mind")); Q->SetVerb(TEXT("POST")); Q->SetHeader(TEXT("Content-Type"), TEXT("application/json")); Q->SetHeader(TEXT("x-game"), TEXT("1")); Q->SetTimeout(Secs); Q->SetContentAsString(Body); const double T0 = FPlatformTime::Seconds();
	Q->OnProcessRequestComplete().BindLambda([Then, T0, K = FString(Kind)](FHttpRequestPtr, FHttpResponsePtr A, bool bOk) { TSharedPtr<FJsonObject> O; const int32 Code = A.IsValid() ? A->GetResponseCode() : 0; if (!(bOk && Code == 200 && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(A->GetContentAsString()), O) && O.IsValid() && !O->HasField(TEXT("asleep")))) O.Reset(); UE_LOG(LogTemp, Display, TEXT("541| a mind, asked for %s, %s after %.1f s (%d)"), *K, O ? TEXT("answered") : TEXT("said nothing"), FPlatformTime::Seconds() - T0, Code); Then(O); });
	if (!Q->ProcessRequest()) Then(nullptr);
}

void FFMind::Ready()
{
	if (FFTested()) return; static double Last = -1e9; const double T0 = FPlatformTime::Seconds(); if (T0 - Last < 60) return; Last = T0;
	const FHttpRequestRef Q = FHttpModule::Get().CreateRequest(); Q->SetURL(TEXT("http://127.0.0.1:4177/mind/ready")); Q->SetVerb(TEXT("POST")); Q->SetHeader(TEXT("Content-Type"), TEXT("text/plain")); Q->SetHeader(TEXT("x-game"), TEXT("1")); Q->SetTimeout(60); Q->SetContentAsString(TEXT("."));
	Q->OnProcessRequestComplete().BindLambda([T0](FHttpRequestPtr, FHttpResponsePtr A, bool bOk) { UE_LOG(LogTemp, Display, TEXT("541| a mind, called ahead, %s after %.1f s"), bOk && A.IsValid() && A->GetResponseCode() == 200 ? *A->GetContentAsString().Left(60) : TEXT("said nothing"), FPlatformTime::Seconds() - T0); }); Q->ProcessRequest();
}

void FFMind::Ask(const FString& Who, const FString& Scene, const FString& Rules, const FString& Said, TFunction<void(const FString&)> Then)
{
	Json(TEXT("npc"), TEXT("fast"), FString::Printf(TEXT("You are %s.\nWhere: %s.\n%s\n\nThey have just said to you, word for word: \"%s\"\n\nAnswer in character, out loud, in one or two short dry sentences. Never explain a joke. Never say you are a model. Reply with JSON only: {\"say\":\"...\"}"), *Who, *Scene, *Rules, *Said.Left(200).Replace(TEXT("\""), TEXT("'"))), 24, [Then](TSharedPtr<FJsonObject> O) { FString S; if (O) O->TryGetStringField(TEXT("say"), S); Then(S.Left(220)); });
}
