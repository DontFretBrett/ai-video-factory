import Vision; import CoreImage; import Foundation; import ImageIO; import UniformTypeIdentifiers
let ctx=CIContext()
for p in CommandLine.arguments.dropFirst() {
  let parts=p.split(separator:"=").map(String.init); let u=URL(fileURLWithPath:parts[0])
  let h=VNImageRequestHandler(url:u); let r=VNGenerateForegroundInstanceMaskRequest()
  do { try h.perform([r]); guard let o=r.results?.first else { print("none",p); continue }
    let b=try o.generateMaskedImage(ofInstances:o.allInstances,from:h,croppedToInstancesExtent:true)
    let ci=CIImage(cvPixelBuffer:b); try ctx.writePNGRepresentation(of:ci,to:URL(fileURLWithPath:parts[1]),format:.RGBA8,colorSpace:CGColorSpace(name:CGColorSpace.sRGB)!)
    print("ok",parts[1],Int(ci.extent.width),Int(ci.extent.height),"instances",o.allInstances.count)
  } catch { print("err",p,error) } }
