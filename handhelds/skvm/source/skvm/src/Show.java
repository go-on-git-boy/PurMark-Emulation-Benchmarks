import javax.microedition.lcdui.*;
/* the phone's screen */
final class Show extends Canvas {
	private boolean clean;
	public void paint(Graphics g) { int w=getWidth(),h=getHeight(); if (!clean) { clean=true; g.setColor(0x182030); g.fillRect(0,0,w,h); } g.drawImage(Paint.off,(w-240)/2,(h-304)/2,Graphics.LEFT|Graphics.TOP); }
	void show() { repaint(); serviceRepaints(); }
}
