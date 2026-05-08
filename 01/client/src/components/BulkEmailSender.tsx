// src/components/BulkEmailSender.tsx
import { useState } from 'react';
import axios from 'axios';
import { Upload, Send, FileSpreadsheet, Loader, CheckCircle, XCircle } from 'lucide-react';

const API_URL = 'http://localhost:8000';

interface BulkSendResult {
    total: number;
    sent: number;
    failed: number;
    failures: Array<{ email: string; error: string }>;
}

function BulkEmailSender() {
    const [file, setFile] = useState<File | null>(null);
    const [subject, setSubject] = useState('');
    const [body, setBody] = useState('');
    const [delay, setDelay] = useState(1.0);
    const [loading, setLoading] = useState(false);
    const [preview, setPreview] = useState<{ total: number; emails: string[] } | null>(null);
    const [results, setResults] = useState<BulkSendResult | null>(null);
    const [error, setError] = useState('');

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            const selectedFile = e.target.files[0];
            setFile(selectedFile);
            previewFile(selectedFile);
        }
    };

    const previewFile = async (selectedFile: File) => {
        const formData = new FormData();
        formData.append('file', selectedFile);

        try {
            const response = await axios.post(`${API_URL}/api/preview-emails`, formData);
            if (response.data.success) {
                setPreview({
                    total: response.data.total,
                    emails: response.data.emails
                });
            }
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Error previewing file');
        }
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!file) {
            setError('Please select a file');
            return;
        }
        if (!subject || !body) {
            setError('Please enter subject and body');
            return;
        }

        setLoading(true);
        setError('');
        setResults(null);

        const formData = new FormData();
        formData.append('file', file);
        formData.append('subject', subject);
        formData.append('body', body);
        formData.append('delay', delay.toString());

        try {
            const response = await axios.post(`${API_URL}/api/bulk-send`, formData);
            setResults(response.data.results);
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Error sending emails');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="card">
            <h2>Bulk Email Sender</h2>
            <p className="description">Upload Excel/CSV file with email addresses</p>

            <form onSubmit={handleSubmit}>
                {/* File Upload */}
                <div className="form-group">
                    <label>Excel/CSV File</label>
                    <div className="file-upload-area">
                        <input
                            type="file"
                            accept=".xlsx,.xls,.csv"
                            onChange={handleFileChange}
                            disabled={loading}
                        />
                        <FileSpreadsheet size={24} />
                        <span>{file ? file.name : 'Click or drag file here'}</span>
                    </div>
                </div>

                {/* Preview */}
                {preview && (
                    <div className="preview-box">
                        <h4>📧 Found {preview.total} email addresses:</h4>
                        <div className="email-preview">
                            {preview.emails.map((email, idx) => (
                                <span key={idx} className="email-tag">{email}</span>
                            ))}
                            {preview.total > 20 && <span>... and {preview.total - 20} more</span>}
                        </div>
                    </div>
                )}

                {/* Subject */}
                <div className="form-group">
                    <label>Subject</label>
                    <input
                        type="text"
                        value={subject}
                        onChange={(e) => setSubject(e.target.value)}
                        placeholder="Enter email subject"
                        required
                        disabled={loading}
                    />
                </div>

                {/* Body */}
                <div className="form-group">
                    <label>Message Body</label>
                    <textarea
                        value={body}
                        onChange={(e) => setBody(e.target.value)}
                        placeholder="Enter your message here..."
                        rows={6}
                        required
                        disabled={loading}
                    />
                </div>

                {/* Delay */}
                <div className="form-group">
                    <label>Delay between emails (seconds): {delay}</label>
                    <input
                        type="range"
                        min="0.5"
                        max="5"
                        step="0.5"
                        value={delay}
                        onChange={(e) => setDelay(parseFloat(e.target.value))}
                        disabled={loading}
                    />
                    <small>Recommended: 1 second to avoid rate limits</small>
                </div>

                <button type="submit" disabled={loading}>
                    {loading ? (
                        <>
                            <Loader size={18} className="spinning" />
                            {' Sending...'}
                        </>
                    ) : (
                        <>
                            <Send size={18} />
                            {' Send to All'}
                        </>
                    )}
                </button>
            </form>

            {/* Results */}
            {results && (
                <div className="results-box">
                    <h3>📊 Results</h3>
                    <div className="stats">
                        <div className="stat">
                            <CheckCircle color="green" size={24} />
                            <span>Sent: {results.sent}/{results.total}</span>
                        </div>
                        {results.failed > 0 && (
                            <div className="stat">
                                <XCircle color="red" size={24} />
                                <span>Failed: {results.failed}</span>
                            </div>
                        )}
                    </div>
                    
                    {results.failures.length > 0 && (
                        <div className="failures">
                            <h4>Failed emails:</h4>
                            {results.failures.map((fail, idx) => (
                                <div key={idx} className="failure-item">
                                    <strong>{fail.email}</strong>: {fail.error}
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            )}

            {error && <div className="error">{error}</div>}
        </div>
    );
}

export default BulkEmailSender;