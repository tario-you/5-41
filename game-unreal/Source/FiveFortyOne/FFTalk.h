#pragma once
#include "CoreMinimal.h"
#include "FFRealm.h"

// What a law turns out to mean, and what somebody on the good telephone says back
struct FFFLaw { FString Name, Reading, After, War, Peace, Embargo; std::array<double, Realm::FACS> Lean{}; std::vector<Realm::FFx> Fx, Daily; TOptional<Realm::FLater> Later; bool bWritten = false; };
struct FFFReply { FString Say, Act = TEXT("none"), Memory; std::vector<Realm::FFx> Fx; bool bEnd = false; };
struct FFFEpilogue { TArray<FString> Cards; FString Last; bool bIn = false, bMind = false; }; // what became of it all
namespace FFTalk
{
	void Epilogue(Realm::FCountry& S, const TArray<FString>& Been, const FString& How, TFunction<void(FFFEpilogue)> Then); FString Named(const Realm::FCountry& S); int32 Days(const Realm::FCountry& S); TArray<FString> Still(const Realm::FCountry& S, int32 Most); // the end cards; and, for the list, what the country was called, how long it went on, and who is still in it
	void Law(Realm::FCountry& S, const FString& Text, TFunction<void(FFFLaw)> Then); // read literally, by whoever is awake to read it
	void Envoy(Realm::FCountry& S, int32 Nation, const TArray<TPair<bool, FString>>& Before, const FString& Text, TFunction<void(FFFReply)> Then); // true: you said it
	FString Hello(Realm::FCountry& S, int32 Nation); // how they pick up
	void Asked(Realm::FCountry& S, const FString& Who, const FString& How, int32 Deaths, const FString& Text, TFunction<void(const FString&)> Then); // the one question you get. Nothing comes back when nobody is awake
	void Pitch(Realm::FCountry& S, const FString& Text, const TArray<FString>& Lines, TFunction<void(int32, const FString&)> Then); // the investors: which of the things they might say back, and what the company is called
	void Speech(Realm::FCountry& S, const FString& Before, const FString& Text, const TArray<FString>& Lines, TFunction<void(int32, int32, const FString&)> Then); // nine thousand people: which of them shouts what, how well it went, and what somebody writes on a sign
	void Lobby(Realm::FCountry& S, const FString& Who, const FString& Text, const TArray<FString>& Lines, TFunction<void(int32, int32)> Then); // a senator: which of the things they say back, and how far they moved
	void Reply(Realm::FCountry& S, const FString& Where, const FString& Text, const TArray<FString>& Lines, TFunction<void(int32)> Then); // anybody at all: which of the things they might say back answers what was really said; minus one when nobody is awake
	void Across(Realm::FCountry& S, const TArray<FString>& Moves, const TArray<FString>& Lines, const FString& Last, const FString& Stage, TFunction<void(int32, int32)> Then); // the Clock at the table: which of its moves, and which of the things it says; minus one when it has not made up its mind
}
