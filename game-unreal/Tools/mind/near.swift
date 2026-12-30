// near: the model that comes with this Mac, asked one thing at a time. In: {"id","system","prompt","max","heat","shape"}; out: {"id","text","ms"}. Nothing leaves the Mac and nothing is fetched.
// shape: {"key": "text" | "int" | "yes" | ["one","of","these"] | {..}, or [{..}] for a list of up to 4}: the answer can then be nothing else
import Foundation
import FoundationModels
let model = SystemLanguageModel(useCase: .general, guardrails: .permissiveContentTransformations)
func put(_ o: [String: Any]) { if let d = try? JSONSerialization.data(withJSONObject: o), let s = String(data: d, encoding: .utf8) { print(s); fflush(stdout) } }
switch model.availability { case .available: put(["ready": true]); case .unavailable(let why): put(["ready": false, "why": "\(why)"]); exit(1) }
func schema(_ name: String, _ v: Any) -> DynamicGenerationSchema {
  if let o = v as? [String: Any] { return DynamicGenerationSchema(name: name, properties: ((o["order"] as? [String]) ?? o.keys.sorted()).filter { o[$0] != nil && $0 != "order" }.map { k in .init(name: k, schema: schema(name + "_" + k, o[k]!)) }) }
  if let l = v as? [String] { return DynamicGenerationSchema(name: name, anyOf: l) }
  if let l = v as? [Any], let f = l.first { return DynamicGenerationSchema(arrayOf: schema(name + "_one", f), minimumElements: 2, maximumElements: 4) }
  switch v as? String { case "int": return DynamicGenerationSchema(type: Int.self); case "yes": return DynamicGenerationSchema(type: Bool.self); default: return DynamicGenerationSchema(type: String.self) }
}
var warm: (String, LanguageModelSession)? = nil
while let l = readLine() {
  guard let q = (try? JSONSerialization.jsonObject(with: Data(l.utf8))) as? [String: Any], let id = q["id"] as? String, let system = q["system"] as? String, let prompt = q["prompt"] as? String else { put(["id": "", "error": "bad line"]); continue }
  let t0 = Date(); let s: LanguageModelSession; if let w = warm, w.0 == system { s = w.1 } else { s = LanguageModelSession(model: model, instructions: system) }; warm = nil
  let o = GenerationOptions(temperature: q["heat"] as? Double ?? 0.9, maximumResponseTokens: q["max"] as? Int ?? 400); let ms = { Int(Date().timeIntervalSince(t0) * 1000) }
  do {
    if let sh = q["shape"] { let r = try await s.respond(to: prompt, schema: try GenerationSchema(root: schema("answer", sh), dependencies: []), options: o); put(["id": id, "text": r.content.jsonString, "ms": ms()]) }
    else { let r = try await s.respond(to: prompt, options: o); put(["id": id, "text": r.content, "ms": ms()]) }
  } catch { put(["id": id, "error": "\(error)".prefix(300).description, "ms": ms()]) }
  let n = LanguageModelSession(model: model, instructions: system); n.prewarm(); warm = (system, n)
}
