import com.skt.m.AudioClip;
import com.skt.m.AudioSystem;
import java.io.InputStream;
/* one tune for each scene. play() of a clip comes back only when the tune is over, so it has a thread of its own */
final class Sound implements Runnable {
	private final AudioClip[] clip=new AudioClip[4]; private int now=-1; private boolean fresh;
	Sound() throws Exception { for (int i=0;i<4;i++) { InputStream s=getClass().getResourceAsStream("/tune"+i+".mmf"); byte[] b=new byte[8192]; int n=0,k; while ((k=s.read(b,n,b.length-n))>0) n+=k; s.close(); clip[i]=AudioSystem.getAudioClip("mmf"); clip[i].open(b,0,n); } new Thread(this).start(); }
	synchronized void play(int i) { now=i; fresh=true; notifyAll(); }
	void stop() { if (now>=0) try { clip[now].stop(); } catch (Exception e) { } }
	public void run() { for (;;) { int i; synchronized (this) { while (!fresh) try { wait(); } catch (InterruptedException e) { } fresh=false; i=now; } try { clip[i].play(); } catch (Exception e) { } } }
}
