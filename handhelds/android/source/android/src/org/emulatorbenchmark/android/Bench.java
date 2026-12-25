package org.emulatorbenchmark.android;

import android.app.Activity;
import android.media.AudioFormat;
import android.media.AudioManager;
import android.media.AudioTrack;
import android.opengl.GLSurfaceView;
import android.os.Bundle;
import android.view.Window;
import android.view.WindowManager;
import javax.microedition.khronos.egl.EGLConfig;
import javax.microedition.khronos.opengles.GL10;

/** The Android side of the game: a view that asks for picture after picture, and a thread for the sound. */
public class Bench extends Activity implements GLSurfaceView.Renderer, Runnable {
    static { System.loadLibrary("bench"); }
    static native void picture(long nanoseconds, int width, int height);
    static native void sound(short[] to, int count);
    private GLSurfaceView view;
    private int width = 1, height = 1;
    private long began;
    private volatile boolean playing;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN | WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        view = new GLSurfaceView(this);
        view.setEGLContextClientVersion(2);
        view.setRenderer(this);
        setContentView(view);
        playing = true;
        new Thread(this).start();
    }

    @Override public void onDestroy() {
        playing = false;
        super.onDestroy();
        System.exit(0); // the next start begins afresh
    }

    public void onSurfaceCreated(GL10 gl, EGLConfig config) { }

    public void onSurfaceChanged(GL10 gl, int w, int h) { width = w; height = h; }

    public void onDrawFrame(GL10 gl) {
        if (began == 0) began = System.nanoTime();
        picture(System.nanoTime() - began, width, height);
    }

    public void run() {
        try {
            int least = AudioTrack.getMinBufferSize(44100, AudioFormat.CHANNEL_OUT_STEREO, AudioFormat.ENCODING_PCM_16BIT);
            AudioTrack track = new AudioTrack(AudioManager.STREAM_MUSIC, 44100, AudioFormat.CHANNEL_OUT_STEREO, AudioFormat.ENCODING_PCM_16BIT, Math.max(least, 8192), AudioTrack.MODE_STREAM);
            short[] piece = new short[1024];
            track.play();
            while (playing) {
                sound(piece, piece.length);
                if (track.write(piece, 0, piece.length) < 0) return;
            }
        } catch (RuntimeException e) {
            // without sound then
        }
    }
}
