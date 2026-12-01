// Face box and palm points for every frame in a folder (Apple Vision).
// Usage: anchors_bin <dir of .jpg>
// One line per frame:  name F x y w h | none  [P side px py size conf]...
//   F: largest face, 0..1, top-left origin.
//   P: one hand - side L/R (as seen by Vision), palm centre (mean of wrist and the
//      four finger bases), hand size (wrist -> middle finger tip), mean confidence.
import Foundation
import Vision
import AppKit

let dir = CommandLine.arguments[1]
let files = try! FileManager.default.contentsOfDirectory(atPath: dir).filter { $0.hasSuffix(".jpg") }.sorted()
for f in files {
    autoreleasepool {
        guard let img = NSImage(contentsOfFile: dir + "/" + f),
              let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { return }
        let fr = VNDetectFaceRectanglesRequest()
        let hr = VNDetectHumanHandPoseRequest(); hr.maximumHandCount = 2
        try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([fr, hr])
        var out = f
        let faces = (fr.results ?? []).sorted { $0.boundingBox.width > $1.boundingBox.width }
        if let b = faces.first?.boundingBox {
            out += " F \(b.minX) \(1 - b.maxY) \(b.width) \(b.height)"
        } else { out += " none" }
        for h in hr.results ?? [] {
            guard let p = try? h.recognizedPoints(.all) else { continue }
            let base: [VNHumanHandPoseObservation.JointName] = [.wrist, .indexMCP, .middleMCP, .ringMCP, .littleMCP]
            let pts = base.compactMap { p[$0] }.filter { $0.confidence > 0.3 }
            guard pts.count >= 4, let w = p[.wrist], let tip = p[.middleTip], w.confidence > 0.3, tip.confidence > 0.3 else { continue }
            let cx = pts.map { $0.location.x }.reduce(0, +) / Double(pts.count)
            let cy = pts.map { $0.location.y }.reduce(0, +) / Double(pts.count)
            let size = hypot(tip.location.x - w.location.x, (tip.location.y - w.location.y) * Double(cg.height) / Double(cg.width))
            let conf = pts.map { Double($0.confidence) }.reduce(0, +) / Double(pts.count)
            let side = h.chirality == .left ? "L" : (h.chirality == .right ? "R" : "U")
            out += " P \(side) \(cx) \(1 - cy) \(size) \(String(format: "%.2f", conf))"
        }
        print(out)
    }
}
