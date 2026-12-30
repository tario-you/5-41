// ear.c : what the game plays, into a file instead of into the Mac's loudspeakers. Loaded into the game beside fewcores.dylib (DYLD_INSERT_LIBRARIES). The engine builds its AUGraph as always;
// the graph is never started and no device is ever opened or set: a thread of ours asks the engine for its samples at the pace of the clock and writes them, raw, two channels of 32-bit floats, into FF_EAR.
// Without FF_EAR it takes everything and keeps nothing, so nothing is ever heard with it. The rate is the engine's: its log says "Sample Rate".
#include <AudioToolbox/AudioToolbox.h>
#include <CoreAudio/CoreAudio.h>
#include <dlfcn.h>
#include <mach/mach_time.h>
#include <math.h>
#include <pthread.h>
#include <stdatomic.h>
#include <mach/mach.h>
#include <mach/thread_policy.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <time.h>
static AURenderCallbackStruct Cb; static atomic_int On = 0; static pthread_t Th, Wr; static double Rate = 48000; static FILE *Out, *When;
static double now(void) { static mach_timebase_info_data_t b; if (!b.denom) mach_timebase_info(&b); return mach_absolute_time() * 1e-9 * b.numer / b.denom; }
// The clock of a real device: a thread the Mac serves first, like CoreAudio's own (an ordinary one came up to 50 ms late on a full Mac and then asked twice in a row, which tore holes no player would hear, 12-29, 10:15 PM).
// What it asks goes through a ring to a slow thread that writes, so no disk holds it up. If it is late all the same, the Mac had held the whole game: the lost turns become silence, as from a device, and NAME.f32.held says where and how long, so that they are not taken for the engine's
#define N 512
#define RING 2048
static float ring[RING][N * 2]; static atomic_llong Put = 0, Got = 0; static FILE *Held;
static void *scribe(void *x) { for (;;) { long long a = atomic_load(&Got), b = atomic_load(&Put); if (a == b) { if (!atomic_load(&On)) return NULL; usleep(20000); continue; } if (Out) fwrite(ring[a % RING], 1, sizeof ring[0], Out); atomic_store(&Got, a + 1); if (a % 94 == 0 && Out) fflush(Out); } }
// The thread that mixes, by its name. FF_RT=1 : tries, without a build, what the game would do itself: that thread gets the class of a real-time thread
static thread_act_t Mix = 0;
static void mixer(double k) {
	thread_act_array_t t; mach_msg_type_number_t c = 0; if (task_threads(mach_task_self(), &t, &c)) return; for (unsigned i = 0; i < c; i++) { char m[64] = ""; pthread_t h = pthread_from_mach_thread_np(t[i]); if (!h || pthread_getname_np(h, m, sizeof m) || strncmp(m, "AudioMixerRenderThread", 22)) continue; Mix = t[i]; if (!getenv("FF_RT")) continue;
		thread_time_constraint_policy_data_t q = {(uint32_t)(1024 / Rate * k), (uint32_t)(.004 * k), (uint32_t)(.012 * k), 1}; kern_return_t r = thread_policy_set(t[i], THREAD_TIME_CONSTRAINT_POLICY, (thread_policy_t)&q, THREAD_TIME_CONSTRAINT_POLICY_COUNT); fprintf(stderr, "ear: %s is a real-time thread: %s\n", m, r ? "refused" : "yes"); }
}
// FF_WHY=1 : whenever the engine has nothing to give, where its mixing thread stands at that moment, into NAME.f32.why: the sample, whether it runs (1), waits (3) or is stopped, and its calls from the inside out, as addresses in the program (why.py gives them names)
static FILE *Why; static void why(long long n) {
	if (!Why || !Mix) return; struct thread_basic_info b; mach_msg_type_number_t c = THREAD_BASIC_INFO_COUNT; if (thread_info(Mix, THREAD_BASIC_INFO, (thread_info_t)&b, &c)) return; arm_thread_state64_t s; c = ARM_THREAD_STATE64_COUNT; unsigned long long a[24]; int d = 0;
	if (thread_suspend(Mix)) return; if (!thread_get_state(Mix, ARM_THREAD_STATE64, (thread_state_t)&s, &c)) { a[d++] = arm_thread_state64_get_pc(s); a[d++] = arm_thread_state64_get_lr(s); unsigned long long f = arm_thread_state64_get_fp(s), q[2]; vm_size_t g; while (d < 24 && f && !vm_read_overwrite(mach_task_self(), f, 16, (vm_address_t)q, &g)) { a[d++] = q[1]; if (q[0] <= f) break; f = q[0]; } } thread_resume(Mix);
	fprintf(Why, "%lld %d", n, b.run_state); for (int i = 0; i < d; i++) { Dl_info o; if (!dladdr((void *)a[i], &o) || !o.dli_fname) { fprintf(Why, " ?"); continue; } const char *m = strrchr(o.dli_fname, '/'); if (strstr(o.dli_fname, "/MacOS/FiveFortyOne")) fprintf(Why, " @%llx", a[i] - (unsigned long long)o.dli_fbase); else fprintf(Why, " %s:%s", m ? m + 1 : o.dli_fname, o.dli_sname ? o.dli_sname : "?"); } fprintf(Why, "\n"); fflush(Why);
}
static void *pump(void *x) {
	mach_timebase_info_data_t b; mach_timebase_info(&b); double k = 1e9 * b.denom / b.numer; thread_time_constraint_policy_data_t q = {(uint32_t)(N / Rate * k), (uint32_t)(.0005 * k), (uint32_t)(.002 * k), 1};
	kern_return_t r = thread_policy_set(mach_thread_self(), THREAD_TIME_CONSTRAINT_POLICY, (thread_policy_t)&q, THREAD_TIME_CONSTRAINT_POLICY_COUNT); fprintf(stderr, "ear: a real device's clock: %s\n", r ? "refused" : "yes");
	usleep(300000); mixer(k); int empty = 1; double next = now(); long long n = 0; AudioTimeStamp ts; memset(&ts, 0, sizeof ts); ts.mFlags = kAudioTimeStampSampleTimeValid;
	while (atomic_load(&On)) {
		float *buf = ring[atomic_load(&Put) % RING]; AudioBufferList l; l.mNumberBuffers = 1; l.mBuffers[0].mNumberChannels = 2; l.mBuffers[0].mDataByteSize = sizeof ring[0]; l.mBuffers[0].mData = buf; memset(buf, 0, sizeof ring[0]); ts.mSampleTime = n; AudioUnitRenderActionFlags f = 0;
		if (Cb.inputProc) Cb.inputProc(Cb.inputProcRefCon, &f, &ts, 0, N, &l); int z = 1; for (int i = 0; z && i < N * 2; i++) z = fabsf(buf[i]) < 2e-6f; if (z && !empty) why(n); empty = z; atomic_fetch_add(&Put, 1);
		if (When && n % (N * 94) == 0) { struct timespec t; clock_gettime(CLOCK_REALTIME, &t); fprintf(When, "%lld %.4f\n", n, t.tv_sec + t.tv_nsec * 1e-9); fflush(When); } // which sample at which second of the clock: about one a second
		n += N; next += N / Rate; double w = next - now(); if (w > 0) { mach_wait_until(mach_absolute_time() + (uint64_t)(w * k)); continue; }
		int lost = (int)(-w * Rate / N); if (lost < 1) continue; if (Held) { fprintf(Held, "%lld %.4f\n", n, -w); fflush(Held); }
		if (-w > .25) next = now(); else for (; lost > 0; lost--) { memset(ring[atomic_load(&Put) % RING], 0, sizeof ring[0]); atomic_fetch_add(&Put, 1); n += N; next += N / Rate; } // a long standstill is left out of the recording, a short one is in it
	}
	return NULL;
}
// Only what the game's own program asks for is ours. The Mac's film reader (AVAssetReader, FFFilm.cpp) has graphs of its own inside: with those taken as well every film came without its sound (12-29, 9:31 PM)
static int ours(const void *from) { Dl_info i; return dladdr(from, &i) && i.dli_fname && strstr(i.dli_fname, "/MacOS/FiveFortyOne"); }
#define OURS ours(__builtin_return_address(0))
static OSStatus set_cb(AUGraph g, AUNode n, UInt32 b, const AURenderCallbackStruct *c) { if (!OURS) return AUGraphSetNodeInputCallback(g, n, b, c); if (c) Cb = *c; return noErr; }
static OSStatus init_(AUGraph g) { return OURS ? noErr : AUGraphInitialize(g); }
static OSStatus start_(AUGraph g) {
	if (!OURS) return AUGraphStart(g); if (atomic_exchange(&On, 1)) return noErr; const char *p = getenv("FF_EAR"); if (p && !Out) { Out = fopen(p, "wb"); char q[1100]; snprintf(q, sizeof q, "%s.when", p); When = fopen(q, "w"); snprintf(q, sizeof q, "%s.held", p); Held = fopen(q, "w"); if (getenv("FF_WHY")) { snprintf(q, sizeof q, "%s.why", p); Why = fopen(q, "w"); } }
	pthread_create(&Th, NULL, pump, NULL); pthread_create(&Wr, NULL, scribe, NULL); fprintf(stderr, "ear: the engine plays into %s, no device is open\n", p ? p : "nothing"); return noErr;
}
static OSStatus stop_(AUGraph g) { if (!OURS) return AUGraphStop(g); if (atomic_exchange(&On, 0)) { pthread_join(Th, NULL); pthread_join(Wr, NULL); } if (Out) fflush(Out); return noErr; }
static OSStatus set_prop(AudioObjectID o, const AudioObjectPropertyAddress *a, UInt32 s, const void *q, UInt32 n, const void *d) { return OURS ? noErr : AudioObjectSetPropertyData(o, a, s, q, n, d); } // the Mac's own sound settings stay as they are
static OSStatus unit_start(AudioUnit u) { AudioComponentDescription d = {0}; AudioComponentGetDescription(AudioComponentInstanceGetComponent(u), &d); if (d.componentSubType == kAudioUnitSubType_GenericOutput) return AudioOutputUnitStart(u); /* one that only reckons, with no loudspeaker behind it: the film reader has it */ fprintf(stderr, "ear: somebody else wanted to start an output, refused\n"); return -1; }
static OSStatus get_prop(AudioObjectID o, const AudioObjectPropertyAddress *a, UInt32 s, const void *q, UInt32 *n, void *d) { OSStatus r = AudioObjectGetPropertyData(o, a, s, q, n, d); if (!r && OURS && a && a->mSelector == kAudioDevicePropertyNominalSampleRate && n && *n == 8 && d) { *(double *)d = 48000; Rate = 48000; } return r; } // the rate the movie's sound has
#define SWAP(ours, theirs) __attribute__((used, section("__DATA,__interpose"))) static struct { const void *a, *b; } s_##ours = {(const void *)ours, (const void *)theirs};
SWAP(set_cb, AUGraphSetNodeInputCallback) SWAP(init_, AUGraphInitialize) SWAP(start_, AUGraphStart) SWAP(stop_, AUGraphStop) SWAP(set_prop, AudioObjectSetPropertyData) SWAP(unit_start, AudioOutputUnitStart) SWAP(get_prop, AudioObjectGetPropertyData)
