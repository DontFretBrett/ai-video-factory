import AVFoundation; import Vision; import CoreImage; import Foundation
// matte <in.mp4> : writes 8-bit gray person mask frames (W x H of the video) to stdout
let url=URL(fileURLWithPath:CommandLine.arguments[1]); let asset=AVURLAsset(url:url)
let sem=DispatchSemaphore(value:0); var track:AVAssetTrack!
Task{ track=try! await asset.loadTracks(withMediaType:.video)[0]; sem.signal() }; sem.wait()
let rd=try! AVAssetReader(asset:asset); let o=AVAssetReaderTrackOutput(track:track,outputSettings:[kCVPixelBufferPixelFormatTypeKey as String:kCVPixelFormatType_32BGRA]); rd.add(o); rd.startReading()
let rq=VNGeneratePersonSegmentationRequest(); rq.qualityLevel = .accurate; rq.outputPixelFormat=kCVPixelFormatType_OneComponent8
let sq=VNSequenceRequestHandler(); let ctx=CIContext(options:[.workingColorSpace:NSNull(),.outputColorSpace:NSNull()]); let out=FileHandle.standardOutput
while let sb=o.copyNextSampleBuffer(), let pb=CMSampleBufferGetImageBuffer(sb) { autoreleasepool {
  let W=CVPixelBufferGetWidth(pb),H=CVPixelBufferGetHeight(pb); try! sq.perform([rq],on:pb); let m=rq.results![0].pixelBuffer
  let ci=CIImage(cvPixelBuffer:m).transformed(by:CGAffineTransform(scaleX:CGFloat(W)/CGFloat(CVPixelBufferGetWidth(m)),y:CGFloat(H)/CGFloat(CVPixelBufferGetHeight(m))))
  var d=Data(count:W*H); d.withUnsafeMutableBytes{ ctx.render(ci,toBitmap:$0.baseAddress!,rowBytes:W,bounds:CGRect(x:0,y:0,width:W,height:H),format:.R8,colorSpace:nil) }; out.write(d) } }
