// Sha256Tests.swift — the published vectors, and agreement with CryptoKit where it exists.
//
// The fallback this checks exists because an unguarded `import CryptoKit` broke the Linux build
// (1c6a4b8a) and nothing said so for three days: the Mac kept building, and the break only surfaced
// when a compute-box pin was next built. So the fallback is compiled everywhere and checked here on
// every platform — a Linux-only fallback tested only on Linux is tested nowhere in practice.

import Foundation
import Testing
@testable import EvalCore

#if canImport(CryptoKit)
import CryptoKit
#endif

@Suite struct Sha256Tests {

    static func hexOfPlain(_ s: String) -> String {
        Sha256.digest(Array(s.utf8)).map { String(format: "%02x", $0) }.joined()
    }

    @Test("FIPS 180-4 vectors")
    func publishedVectors() {
        // Empty (one padded block), "abc" (the canonical short case), and the 56-byte message that
        // forces a SECOND block because the length no longer fits after the 0x80 byte — the three
        // together cover both padding branches.
        #expect(Self.hexOfPlain("") == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
        #expect(Self.hexOfPlain("abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        #expect(Self.hexOfPlain("abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq")
                == "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1")
    }

    @Test("a one-byte change changes the digest")
    func sensitivity() {
        // The positive control: without it, a digest function that returned a constant would pass
        // nothing above except by coincidence, and one that ignored its input would pass none of it
        // — but a function that hashed only the first block would pass the first two vectors.
        #expect(Self.hexOfPlain("abc") != Self.hexOfPlain("abd"))
        let long = String(repeating: "a", count: 200)
        #expect(Self.hexOfPlain(long) != Self.hexOfPlain(long + "a"))
    }

    @Test("hex() and the plain digest agree, on every length that crosses a block boundary")
    func hexMatchesPlain() {
        for n in [0, 1, 55, 56, 63, 64, 65, 119, 120, 127, 128, 200, 1000] {
            let s = String(repeating: "x", count: n)
            #expect(Sha256.hex(s) == Self.hexOfPlain(s), "length \(n)")
        }
    }

    #if canImport(CryptoKit)
    @Test("the fallback agrees with CryptoKit on random inputs")
    func agreesWithCryptoKit() {
        var rng = SystemRandomNumberGenerator()
        for _ in 0..<50 {
            let n = Int.random(in: 0...300, using: &rng)
            let bytes = (0..<n).map { _ in UInt8.random(in: 0...255, using: &rng) }
            let want = CryptoKit.SHA256.hash(data: Data(bytes)).map { String(format: "%02x", $0) }.joined()
            let got = Sha256.digest(bytes).map { String(format: "%02x", $0) }.joined()
            #expect(got == want, "length \(n)")
        }
    }
    #endif
}
