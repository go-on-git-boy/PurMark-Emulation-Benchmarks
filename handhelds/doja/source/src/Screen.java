import com.nttdocomo.ui.Canvas;
import com.nttdocomo.ui.Graphics;

/* the phone's screen: the picture of 240 x 320 stands in the middle */
final class Screen extends Canvas {
	private Graphics g; private int[] now;
	public void paint(Graphics to) { if (now!=null) to.setRGBPixels((getWidth()-Draw.W)/2,(getHeight()-Draw.H)/2,Draw.W,Draw.H,now,0); }
	void show(int[] picture) { if (g==null) g=getGraphics(); now=picture; g.lock(); paint(g); g.unlock(true); }
}
