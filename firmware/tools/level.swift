// Prints the input level of the "PTT Mic" audio device, ten times a second.
//
//   swift tools/level.swift [seconds] [device-name-substring]
//
// Each line: time, RMS and peak in dBFS, and the share of samples that are
// exactly zero (gated silence reads 100% zero). Also saves the capture to
// /tmp/ptt_capture.raw (mono float32, 48 kHz) for closer inspection.
import AVFoundation
import Foundation

let args = CommandLine.arguments
let seconds = args.count > 1 ? Double(args[1]) ?? 10 : 10
let match = args.count > 2 ? args[2] : "PTT Mic"

let devices = AVCaptureDevice.DiscoverySession(
    deviceTypes: [.microphone], mediaType: .audio, position: .unspecified).devices
guard let dev = devices.first(where: { $0.localizedName.contains(match) }) else {
    print("No audio input matching '\(match)'. Found: \(devices.map { $0.localizedName })")
    exit(1)
}
print("Recording \(seconds)s from \(dev.localizedName)")

final class Meter: NSObject, AVCaptureAudioDataOutputSampleBufferDelegate {
    var samples: [Float] = []
    var window: [Float] = []
    lazy var start = Date()   // set by the first buffer
    let out = FileHandle(forWritingAtPath: {
        FileManager.default.createFile(atPath: "/tmp/ptt_capture.raw", contents: nil)
        return "/tmp/ptt_capture.raw"
    }())!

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
        mono.withUnsafeBufferPointer { out.write(Data(buffer: $0)) }
        window += mono
        let per = Int(asbd.mSampleRate / 10)
        while window.count >= per {
            let w = Array(window.prefix(per)); window.removeFirst(per)
            let rms = sqrt(w.reduce(0) { $0 + $1 * $1 } / Float(per))
            let peak = w.map { abs($0) }.max() ?? 0
            let zeros = w.filter { $0 == 0 }.count * 100 / per
            let db = { (x: Float) in x > 0 ? String(format: "%6.1f", 20 * log10(x)) : "  -inf" }
            let t = String(format: "%5.1f", Date().timeIntervalSince(start))
            let bar = String(repeating: "#", count: max(0, Int((20 * log10(max(rms, 1e-9)) + 90) / 2)))
            print("\(t)s rms \(db(rms)) dB  peak \(db(peak)) dB  zero \(zeros)%  \(bar)")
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
print("Saved /tmp/ptt_capture.raw (float32 mono). Format: \(output.audioSettings ?? [:])")
