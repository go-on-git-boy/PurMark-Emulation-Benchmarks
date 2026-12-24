/* al.h : the names of OpenAL that the game uses, by its public description */
typedef unsigned int ALuint; typedef int ALint; typedef struct ALCdevice ALCdevice; typedef struct ALCcontext ALCcontext;
#define AL_PITCH 0x1003
#define AL_POSITION 0x1004
#define AL_LOOPING 0x1007
#define AL_BUFFER 0x1009
#define AL_GAIN 0x100A
#define AL_ROLLOFF_FACTOR 0x1021
#define AL_FORMAT_MONO16 0x1101
ALCdevice* alcOpenDevice(const char*); ALCcontext* alcCreateContext(ALCdevice*,const ALint*); signed char alcMakeContextCurrent(ALCcontext*);
void alGenSources(int,ALuint*); void alGenBuffers(int,ALuint*); void alBufferData(ALuint,int,const void*,int,int); void alSourcef(ALuint,int,float); void alSource3f(ALuint,int,float,float,float); void alSourcei(ALuint,int,ALint); void alSourcePlay(ALuint); void alSourceStop(ALuint);
