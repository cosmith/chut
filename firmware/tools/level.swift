// swift tools/level.swift [seconds] [exact device name]
// Report levels and 1 kHz energy every 100 ms. No audio is saved.
import AVFoundation
import Foundation

let args = CommandLine.arguments
let seconds = args.count > 1 ? Double(args[1]) ?? 10 : 10
let match = args.count > 2 ? args[2] : "Chut Test"

let devices = AVCaptureDevice.DiscoverySession(
    deviceTypes: [.microphone], mediaType: .audio, position: .unspecified).devices
guard let dev = devices.first(where: { $0.localizedName == match }) else {
    print("No audio input matching '\(match)'. Found: \(devices.map { $0.localizedName })")
    exit(1)
}
print("Metering \(seconds)s from \(dev.localizedName)")

final class Meter: NSObject, AVCaptureAudioDataOutputSampleBufferDelegate {
    var window: [Float] = []
    lazy var start = Date()   // set by the first buffer
    func captureOutput(_ output: AVCaptureOutput, didOutput sb: CMSampleBuffer, from c: AVCaptureConnection) {
        var abl = AudioBufferList()
        var block: CMBlockBuffer?
        CMSampleBufferGetAudioBufferListWithRetainedBlockBuffer(
            sb, bufferListSizeNeededOut: nil, bufferListOut: &abl,
            bufferListSize: MemoryLayout<AudioBufferList>.size, blockBufferAllocator: nil,
            blockBufferMemoryAllocator: nil, flags: 0, blockBufferOut: &block)
        guard let fmt = CMSampleBufferGetFormatDescription(sb),
              let asbd = CMAudioFormatDescriptionGetStreamBasicDescription(fmt)?.pointee,
              let data = abl.mBuffers.mData else { return }
        let n = Int(abl.mBuffers.mDataByteSize) / Int(asbd.mBytesPerFrame)
        let ch = Int(asbd.mChannelsPerFrame)
        var mono = [Float](repeating: 0, count: n)
        if asbd.mFormatFlags & kAudioFormatFlagIsFloat != 0 {
            let p = data.assumingMemoryBound(to: Float.self)
            for i in 0..<n { mono[i] = p[i * ch] }
        } else if asbd.mBitsPerChannel == 16 {
            let p = data.assumingMemoryBound(to: Int16.self)
            for i in 0..<n { mono[i] = Float(p[i * ch]) / 32768 }
        } else {
            let p = data.assumingMemoryBound(to: Int32.self)
            for i in 0..<n { mono[i] = Float(p[i * ch]) / 2147483648 }
        }
        window += mono
        let per = Int(asbd.mSampleRate / 10)
        while window.count >= per {
            let w = Array(window.prefix(per)); window.removeFirst(per)
            let rms = sqrt(w.reduce(0) { $0 + $1 * $1 } / Float(per))
            let peak = w.map { abs($0) }.max() ?? 0
            let zeros = w.filter { $0 == 0 }.count * 100 / per
            let db = { (x: Float) in x > 0 ? String(format: "%6.1f", 20 * log10(x)) : "  -inf" }
            let t = String(format: "%5.1f", Date().timeIntervalSince(start))
            var re = 0.0, im = 0.0
            let omega = 2 * Double.pi * 1000 / asbd.mSampleRate
            for (i, sample) in w.enumerated() {
                re += Double(sample) * cos(omega * Double(i))
                im += Double(sample) * sin(omega * Double(i))
            }
            let tone = Float(2 * hypot(re, im) / Double(per))
            print("\(t)s rms \(db(rms)) peak \(db(peak)) 1kHz \(db(tone)) dBFS zero \(zeros)%")
            fflush(stdout)
        }
    }
}

let session = AVCaptureSession()
let input = try AVCaptureDeviceInput(device: dev)
session.addInput(input)
let output = AVCaptureAudioDataOutput()
let meter = Meter()
output.setSampleBufferDelegate(meter, queue: DispatchQueue(label: "audio"))
session.addOutput(output)
session.startRunning()
RunLoop.main.run(until: Date().addingTimeInterval(seconds))
session.stopRunning()
