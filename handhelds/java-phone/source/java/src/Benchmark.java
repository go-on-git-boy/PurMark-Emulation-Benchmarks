/* Benchmark.java : "Java Phone Benchmark" for phones with MIDP 2.0 (CLDC 1.0, whole numbers only), a picture of 240 x 320 points.
   The game is the one of ../common, moved into Java by hand: with the same amounts of things it gives the same check number.
   Everything is drawn by the program itself into one array of colours, as phones without a 3D chip did it. */
import javax.microedition.midlet.MIDlet;
import javax.microedition.lcdui.Display;

public final class Benchmark extends MIDlet implements Runnable {
	private Screen screen;
	public void startApp() { if (screen==null) { screen=new Screen(); Display.getDisplay(this).setCurrent(screen); new Thread(this).start(); } }
	public void pauseApp() { }
	public void destroyApp(boolean always) { }
	public void run() { Run.whole(screen); }
}
