// Apple Vision text reader, local. swiftc -O apple_vision_read.swift -o /tmp/avr
// usage: avr image.png ...   prints one JSON line per image: {"f":..., "t":[line, ...]} (lines top to bottom)
import Foundation
import Vision
import AppKit

for path in CommandLine.arguments.dropFirst() {
    var lines: [String] = []
    if let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) {
        let req = VNRecognizeTextRequest()
        req.recognitionLevel = .accurate
        req.usesLanguageCorrection = false
        req.minimumTextHeight = 0.0
        try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
        let obs = (req.results ?? []).sorted { $0.boundingBox.midY > $1.boundingBox.midY }
        lines = obs.compactMap { $0.topCandidates(1).first?.string }
    }
    let data = try! JSONSerialization.data(withJSONObject: ["f": (path as NSString).lastPathComponent, "t": lines])
    print(String(data: data, encoding: .utf8)!)
}
