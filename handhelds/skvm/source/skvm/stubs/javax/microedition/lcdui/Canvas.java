package javax.microedition.lcdui;
public abstract class Canvas extends Displayable { protected abstract void paint(Graphics g); public int getWidth() { return 0; } public int getHeight() { return 0; } public final void repaint() { } public final void serviceRepaints() { } }
