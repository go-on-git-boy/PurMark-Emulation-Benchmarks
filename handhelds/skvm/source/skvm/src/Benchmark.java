/* Benchmark.java : "Korean Phone Benchmark" for phones with SK-VM, the Java of SK Telecom (MIDP 1.0 with the additions of com.skt.m) */
import javax.microedition.lcdui.Display;
import javax.microedition.midlet.MIDlet;

public final class Benchmark extends MIDlet implements Runnable {
	public void startApp() { if (Paint.show==null) { Paint.show=new Show(); Display.getDisplay(this).setCurrent(Paint.show); new Thread(this).start(); } }
	public void pauseApp() { }
	public void destroyApp(boolean always) { }
	public void run() { Paint.prepare(); try { Paint.sound=new Sound(); } catch (Throwable e) { Paint.sound=null; } Logic.main_(); }
}
