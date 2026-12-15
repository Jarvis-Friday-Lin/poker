import Foundation
import PDFKit
let base=URL(fileURLWithPath:FileManager.default.currentDirectoryPath)
let files=try FileManager.default.contentsOfDirectory(at:base.appendingPathComponent("42"),includingPropertiesForKeys:nil).filter{$0.pathExtension=="pdf"}.sorted{$0.lastPathComponent<$1.lastPathComponent}
var records:[[String:Any]]=[]
for file in files {
 guard let doc=PDFDocument(url:file) else {continue}
 var pages:[String]=[]
 for i in 0..<doc.pageCount {pages.append(doc.page(at:i)?.string ?? "")}
 records.append(["file":file.lastPathComponent,"pages":pages])
}
let data=try JSONSerialization.data(withJSONObject:records,options:[.prettyPrinted,.sortedKeys])
try data.write(to:base.appendingPathComponent("tmp/pdfs/texts42.json"))
print("Extracted \(records.count) PDFs")
