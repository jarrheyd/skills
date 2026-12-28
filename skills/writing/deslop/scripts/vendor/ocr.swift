// Prints the text Apple Vision reads in each image given, one block per image separated by a line "=====".
import Foundation
import Vision
import AppKit

for path in CommandLine.arguments.dropFirst() {
    var lines: [String] = []
    if let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) {
        let req = VNRecognizeTextRequest()
        req.recognitionLevel = .accurate
        req.usesLanguageCorrection = true
        try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
        for o in (req.results ?? []) { if let t = o.topCandidates(1).first { lines.append(t.string) } }
    }
    print(lines.joined(separator: "\n"))
    print("=====")
}
