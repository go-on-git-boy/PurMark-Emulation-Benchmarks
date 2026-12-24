/* Benchmark.java : "DoJa Benchmark" for Japanese i-mode phones (DoJa 4 and later), a picture of 240 x 320 points.
   The same game as the Java Phone Benchmark: with the same amounts of things it gives the same check number. */
import com.nttdocomo.ui.Display;
import com.nttdocomo.ui.IApplication;

public final class Benchmark extends IApplication implements Runnable {
	private Screen screen;
	public void start() { screen=new Screen(); Display.setCurrent(screen); new Thread(this).start(); }
	public void run() { Run.whole(screen); }
}
