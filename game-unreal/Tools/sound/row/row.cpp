#include <vector>
#include <deque>
#include <memory>
#include <cstdio>
#include <cmath>
#include <cstdint>
#include <string>
#include <algorithm>
using int64=long long; using int32=int; using int16=short; using uint8=unsigned char; struct AFFStage {}; enum { SOUNDGROUP_Default };
template<class T> struct TArray { std::vector<T> v; const T* GetData() const { return v.data(); } T* GetData() { return v.data(); } int32 Num() const { return int32(v.size()); } };
struct FMath { template<class A,class B> static auto Min(A a,B b) { return a<b?a:b; } template<class A,class B,class C> static auto Clamp(A x,B a,C b) { return x<a?a:x>b?b:x; } static double Abs(double a) { return std::fabs(a); } };
struct USoundWaveProcedural { std::deque<uint8> q; int NumChannels=0, SoundGroup=0; float Duration=0; void SetSampleRate(int) {} void QueueAudio(const uint8* p,int n) { q.insert(q.end(),p,p+n); } int GetAvailableAudioByteCount() { return int(q.size()); } };
template<class T> struct TObj { T* p=nullptr; T* Get() const { return p; } };
struct UAudioComponent { TObj<USoundWaveProcedural> Sound; double Fade=-1; bool Dead=false; int Wait=0; void FadeOut(float s,float) { if (Fade<0) Fade=s; } };
template<class T> struct TWeakObjectPtr { T* p=nullptr; T* Get() const { return p; } bool IsValid() const { return p; } void Reset() { p=nullptr; } T* operator->() const { return p; } TWeakObjectPtr& operator=(T* q) { p=q; return *this; } };
template<class T> T* NewObject(AFFStage*) { return new T; } template<class T,class U> T* Cast(U* u) { return u; } std::vector<UAudioComponent*> On;
struct UGameplayStatics { static UAudioComponent* SpawnSound2D(AFFStage*,USoundWaveProcedural* w,float,float,float,void*,bool,bool) { auto* c=new UAudioComponent; c->Sound.p=w; c->Wait=2; On.push_back(c); return c; } };
struct FRoll { std::string Name; TArray<uint8> Pcm; double Long=0; bool bHeard=true; }; using FRollP=std::shared_ptr<FRoll>;
struct FScreen { TWeakObjectPtr<UAudioComponent> Voice;
#include "lines.inc"
};
static double Dt=1/60.; struct FApp { static double GetDeltaTime() { return Dt; } };
static FRollP Load(const char* dir,const std::string& n) { auto r=std::make_shared<FRoll>(); r->Name=n; FILE* f=fopen((std::string(dir)+"/"+n+".pcm").c_str(),"rb"); uint8 b[65536]; size_t k; while ((k=fread(b,1,sizeof b,f))>0) r->Pcm.v.insert(r->Pcm.v.end(),b,b+k); fclose(f); r->Long=std::round(r->Pcm.Num()/192000.*30)/30; return r; }
int main(int c,char** v) // DIR MODE FPS films...
{
	const char* dir=v[1]; const std::string mode=v[2]; Dt=1./atof(v[3]); std::vector<FRollP> R; for (int i=4;i<c;i++) R.push_back(Load(dir,v[i])); AFFStage St; AFFStage* S=&St; auto Sc=std::make_shared<FScreen>(); std::vector<float> Out; double now=0; int64 made=0; double worst=0, last=0, endlag=0; const int Ahead=4;
	auto Engine=[&](bool runs) { // gives out 1024 at a time, four of them ahead of what is heard
		if (!runs) { made=std::max<int64>(made,int64(now*48000)/1024*1024); return; } while (made<int64(now*48000)+Ahead*1024) { std::vector<float> b(2048,0.f); for (auto* u:On) { if (u->Dead) continue; if (u->Wait>0) { continue; } auto& q=u->Sound.p->q; for (int i=0;i<1024;i++) for (int k=0;k<2;k++) { int16 s=0; if (q.size()>=2) { s=int16(q[0]|(q[1]<<8)); q.pop_front(); q.pop_front(); } double g=1; if (u->Fade>=0) g=std::max(0.,1-(i/48000.)/.03); b[i*2+k]+=float(s*g); } if (u->Fade>=0) u->Dead=true; } if (int64(Out.size())<made*2) Out.resize(made*2,0.f); Out.insert(Out.end(),b.begin(),b.end()); made+=1024; } };
	double Over=0; std::string say;
	for (size_t i=0;i<R.size();i++)
	{
		FRollP Now=R[i], Then=i+1<R.size()?R[i+1]:nullptr; auto T=std::make_shared<double>(Over), Held=std::make_shared<double>(0.); auto bLaid=std::make_shared<bool>(false); Over=0; Sc->Says(S,*Now); const double t0=now; bool skip=false;
		for (;;)
		{
			now+=Dt; for (auto* u:On) if (u->Wait>0) u->Wait--; const bool full=mode=="full"&&i==0&&now-t0>1&&now-t0<1.6, dead=mode=="dead"&&now>1; if (!dead) Engine(!full);
			*T += FMath::Min(FApp::GetDeltaTime(), 1.);
#include "sync.inc"
			if (mode=="skip"&&i==0&&*T>Now->Long-.5) { skip=true; break; }
			if (now-t0>.6 && !(mode=="full"&&i==0&&now-t0<3)) { const double heard=Sc->Past()-Ahead*1024/48000.; if (Sc->Past()<Now->Long-.05) worst=std::max(worst,std::fabs(*T-heard)); }
			if (*T>=Now->Long) break; if (now-t0>Now->Long+10) { printf("never ends\n"); return 1; }
		}
		printf("  %s: %.2f s long, took %.2f; %.3f s of its sound not given out yet\n",Now->Name.c_str(),Now->Long,now-t0,Sc->Voice.IsValid()?std::max(0.,Now->Pcm.Num()/192000.-Sc->Past()):0.); if (skip) Sc->Quiet(); else Over=FMath::Clamp(*T-Now->Long,0.,.05);
	}
	Sc->Quiet(); for (int i=0;i<30;i++) { now+=Dt; Engine(mode!="dead"); } printf("  the picture was never more than %.3f s off what is heard\n",worst); FILE* f=fopen((std::string(dir)+"/"+mode+".out").c_str(),"wb"); fwrite(Out.data(),4,Out.size(),f); fclose(f);
}
