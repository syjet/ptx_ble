import AppKit
let bitmap = NSBitmapImageRep(bitmapDataPlanes:nil, pixelsWide:512, pixelsHigh:512, bitsPerSample:8, samplesPerPixel:4, hasAlpha:true, isPlanar:false, colorSpaceName:.deviceRGB, bytesPerRow:0, bitsPerPixel:0)!
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: bitmap)!
let dark = NSColor(red:0.04,green:0.16,blue:0.25,alpha:1)
let teal = NSColor(red:0.15,green:0.85,blue:0.77,alpha:1)
func block(_ x:Int,_ y:Int,_ size:Int,_ radius:Int,_ color:NSColor){
    color.setFill()
    NSBezierPath(roundedRect:NSMakeRect(CGFloat(x),CGFloat(y),CGFloat(size),CGFloat(size)), xRadius:CGFloat(radius),yRadius:CGFloat(radius)).fill()
}
block(12,12,488,100,dark)
for x in [44,268] {
    for y in [44,268] { block(x,y,200,70,.white) }
}
block(106,106,300,150,dark)
block(129,129,254,127,teal)
block(149,149,214,107,dark)
teal.setStroke()
let tick = NSBezierPath()
tick.lineWidth=24
tick.lineCapStyle = .round
tick.move(to:NSMakePoint(284,284))
tick.line(to:NSMakePoint(335,335))
tick.stroke()
try bitmap.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:"custom_components/ptx_ble/brand/icon.png"))
