import { useRef } from "react";

const ACCEPTED_TYPES = [
  "application/pdf",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
];

export default function ResumeUpload({ file, onFileChange }) {
  const inputRef = useRef(null);

  function acceptFile(candidate) {
    if (!candidate) return;
    const extension = candidate.name.split(".").pop()?.toLowerCase();
    if (!ACCEPTED_TYPES.includes(candidate.type) && !["pdf", "docx"].includes(extension)) {
      alert("Please upload a PDF or DOCX file.");
      return;
    }
    onFileChange(candidate);
  }

  return (
    <div className="upload-area">
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        hidden
        onChange={(event) => acceptFile(event.target.files?.[0])}
      />
      {file ? (
        <div className="uploaded-file">
          <span className="file-icon">PDF</span>
          <div className="file-details"><strong>{file.name}</strong><small>{(file.size / 1024 / 1024).toFixed(2)} MB</small></div>
          <button type="button" className="remove-file" onClick={() => { onFileChange(null); if (inputRef.current) inputRef.current.value = ""; }} aria-label="Remove uploaded file">×</button>
        </div>
      ) : (
        <button type="button" className="upload-prompt" onClick={() => inputRef.current?.click()} onDragOver={(e) => e.preventDefault()} onDrop={(e) => { e.preventDefault(); acceptFile(e.dataTransfer.files?.[0]); }}>
          <span className="upload-icon">↑</span>
          <strong>Drop your resume here or <em>browse</em></strong>
          <small>PDF or DOCX · Choose a file from your device</small>
        </button>
      )}
    </div>
  );
}
