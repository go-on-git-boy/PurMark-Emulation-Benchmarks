/* DIAGNOSTIC ONLY - not part of the PurMark score.
   Threading / sync workload: LWP mutex and condition handoff. */
#include "diag_common.h"
#include <ogc/lwp.h>
#include <ogc/mutex.h>
#include <ogc/cond.h>

static mutex_t mtx;
static cond_t cv;
static volatile unsigned produced;
static volatile unsigned stop_flag;
static lwp_t worker;

static void *thread_main(void *arg)
{
	(void)arg;
	while (!stop_flag) {
		LWP_MutexLock(mtx);
		produced++;
		LWP_CondSignal(cv);
		LWP_MutexUnlock(mtx);
		LWP_YieldThread();
	}
	return NULL;
}

int main(void)
{
	diag_start();
	LWP_MutexInit(&mtx, 0);
	LWP_CondInit(&cv);
	LWP_CreateThread(&worker, thread_main, NULL, NULL, 0, 80);
	unsigned h = 2166136261u;
	for (unsigned frame = 0; frame < 600; frame++) {
		LWP_MutexLock(mtx);
		LWP_CondWait(cv, mtx);
		unsigned p = produced;
		LWP_MutexUnlock(mtx);
		h = diag_mix(h, &p, 4);
		diag_present();
	}
	stop_flag = 1;
	LWP_CondSignal(cv);
	LWP_JoinThread(worker, NULL);
	diag_finish(h, 600);
	return 0;
}
