import javax.microedition.lcdui.Graphics;
import javax.microedition.lcdui.game.GameCanvas;

/* the phone's screen: the picture of 240 x 320 is made to fit if the screen has another size */
final class Screen extends GameCanvas {
	private int[] line; private Graphics g; private int gw,gh;
	Screen() { super(true); setFullScreenMode(true); }
	void show(int[] picture) { int w=getWidth(),h=getHeight(); if (g==null||w!=gw||h!=gh) { g=getGraphics(); gw=w; gh=h; g.setColor(0x121824); g.fillRect(0,0,w,h); }
		if (w==Draw.W&&h==Draw.H) g.drawRGB(picture,0,Draw.W,0,0,Draw.W,Draw.H,false);
		else { int a=w,b=w*Draw.H/Draw.W; if (b>h) { b=h; a=h*Draw.W/Draw.H; } int left=(w-a)/2,top=(h-b)/2; if (line==null||line.length<a) line=new int[a]; for (int y=0;y<b;y++) { int from=y*Draw.H/b*Draw.W; for (int x=0;x<a;x++) line[x]=picture[from+x*Draw.W/a]; g.drawRGB(line,0,a,left,top+y,a,1,false); } }
		flushGraphics(); }
}
