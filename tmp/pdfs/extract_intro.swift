import Foundation
import PDFKit
let base=URL(fileURLWithPath:FileManager.default.currentDirectoryPath)
var files:[URL]=[]
for folder in ["入门","基础","other"] {
 files += try FileManager.default.contentsOfDirectory(at:base.appendingPathComponent(folder),includingPropertiesForKeys:nil).filter{$0.pathExtension=="pdf"}
}
files.sort{$0.path<$1.path}
var records:[[String:Any]]=[]
for file in files {
 guard let doc=PDFDocument(url:file) else {continue}
 var pages:[String]=[]
 for i in 0..<doc.pageCount {pages.append(doc.page(at:i)?.string ?? "")}
 records.append(["file":file.path.replacingOccurrences(of:base.path+"/",with:""),"pages":pages])
}
let data=try JSONSerialization.data(withJSONObject:records,options:[.prettyPrinted,.sortedKeys])
try data.write(to:base.appendingPathComponent("tmp/pdfs/intro_texts.json"))
print("Extracted \(records.count) PDFs")
