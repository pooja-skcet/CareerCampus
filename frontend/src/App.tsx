import { useState } from 'react';
import { analyze, AnalyzeResponse, askQuestion } from './api';

type ViewState = 'upload' | 'loading' | 'results';

function App() {
  const [jobDescription, setJobDescription] = useState('');
  const [resumeText, setResumeText] = useState('');
  const [jobFile, setJobFile] = useState<File | null>(null);
  const [resumeFile, setResumeFile] = useState<File | null>(null);
  const [viewState, setViewState] = useState<ViewState>('upload');
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [answerLoading, setAnswerLoading] = useState(false);
  const [error, setError] = useState('');

  const handleAnalyze = async () => {
    if ((!jobDescription && !jobFile) || (!resumeText && !resumeFile)) {
      setError('Please provide both job description and resume.');
      return;
    }
    
    setError('');
    setAnswer('');
    setViewState('loading');
    
    try {
      const data = await analyze({ jobDescription, resumeText, jobFile, resumeFile });
      setResult(data);
      setViewState('results');
    } catch (err: unknown) {
      setError('Could not analyze. Please ensure all required fields are filled.');
      setViewState('upload');
    }
  };

  const handleAsk = async () => {
    if (!result || !question.trim()) return;
    setError('');
    setAnswer('');
    setAnswerLoading(true);
    try {
      const a = await askQuestion({
        question,
        resumeSummary: result.resumeSummary,
        jobSummary: result.jobSummary
      });
      setAnswer(a);
    } catch {
      setError('Unable to answer right now.');
    } finally {
      setAnswerLoading(false);
    }
  };

  const handleNewAnalysis = () => {
    setViewState('upload');
    setResult(null);
    setQuestion('');
    setAnswer('');
    setError('');
    setJobDescription('');
    setResumeText('');
    setJobFile(null);
    setResumeFile(null);
  };

  const getScoreColor = (score: number) => {
    if (score >= 7) return '#22c55e';
    if (score >= 4) return '#f59e0b';
    return '#ef4444';
  };

  const getScoreLabel = (score: number) => {
    if (score >= 7) return 'Excellent Match';
    if (score >= 4) return 'Moderate Match';
    if (score > 0) return 'Low Match';
    return 'No Match';
  };

  return (
    <div className="page">
      <div style={{ marginBottom: 24 }}>
        <h1 style={{ margin: 0, fontSize: '32px', fontWeight: 800 }}>Career Compass</h1>
        <p style={{ margin: '8px 0 0', color: '#64748b', fontSize: '16px' }}>
          Analyze your resume fit and get personalized improvement tips
        </p>
      </div>

      {viewState === 'upload' && (
        <>
          <div className="card">
            <p className="section-title">Job Description</p>
            <p className="field-label">Paste text or upload file</p>
            <textarea
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              placeholder="Paste the job description here..."
              disabled={!!jobFile}
            />
            <div className="file-input" style={{ marginTop: 10 }}>
              <input
                type="file"
                accept=".pdf,.docx,.txt"
                onChange={(e) => {
                  const file = e.target.files?.[0] || null;
                  setJobFile(file);
                  if (file) setJobDescription('');
                }}
              />
              {jobFile && <p style={{ margin: '8px 0 0', fontSize: '14px', color: '#64748b' }}>Selected: {jobFile.name}</p>}
            </div>
          </div>

          <div className="card">
            <p className="section-title">Your Resume</p>
            <p className="field-label">Paste text or upload file</p>
            <textarea
              value={resumeText}
              onChange={(e) => setResumeText(e.target.value)}
              placeholder="Paste your resume text here..."
              disabled={!!resumeFile}
            />
            <div className="file-input" style={{ marginTop: 10 }}>
              <input
                type="file"
                accept=".pdf,.docx,.txt"
                onChange={(e) => {
                  const file = e.target.files?.[0] || null;
                  setResumeFile(file);
                  if (file) setResumeText('');
                }}
              />
              {resumeFile && <p style={{ margin: '8px 0 0', fontSize: '14px', color: '#64748b' }}>Selected: {resumeFile.name}</p>}
            </div>
          </div>

          <div className="row" style={{ alignItems: 'center', marginBottom: 12 }}>
            <button onClick={handleAnalyze} className="primary-button">
              Analyze Fit
            </button>
            {error && <span className="error-text">{error}</span>}
          </div>
        </>
      )}

      {viewState === 'loading' && (
        <div className="loading-container">
          <div className="loading-spinner"></div>
          <h2 style={{ margin: '24px 0 8px', fontSize: '24px', fontWeight: 700 }}>Analyzing Your Resume</h2>
          <p style={{ color: '#64748b', fontSize: '16px' }}>We're comparing your resume with the job description...</p>
        </div>
      )}

      {viewState === 'results' && result && (
        <>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
            <h2 style={{ margin: 0, fontSize: '24px', fontWeight: 700 }}>Analysis Results</h2>
            <button onClick={handleNewAnalysis} className="secondary-button">
              New Analysis
            </button>
          </div>

          <div className="card score-card">
            <div className="score-container">
              <div className="score-circle" style={{ borderColor: getScoreColor(result.score) }}>
                <div className="score-value" style={{ color: getScoreColor(result.score) }}>
                  {result.score.toFixed(1)}
                </div>
                <div className="score-max">/ 10</div>
              </div>
              <div className="score-info">
                <h3 style={{ margin: '0 0 8px', fontSize: '20px', fontWeight: 700 }}>{getScoreLabel(result.score)}</h3>
                <p style={{ margin: 0, color: '#64748b' }}>
                  {result.score >= 7 
                    ? 'Your resume shows strong alignment with the job requirements.'
                    : result.score >= 4
                    ? 'Your resume has some relevant skills but could be improved.'
                    : result.score > 0
                    ? 'Your resume needs significant improvements to match the job requirements.'
                    : 'No matching skills detected. Please review the job description and update your resume accordingly.'}
                </p>
              </div>
            </div>
            <div className="score-bar-container">
              <div 
                className="score-bar" 
                style={{ 
                  width: `${(result.score / 10) * 100}%`,
                  backgroundColor: getScoreColor(result.score)
                }}
              ></div>
            </div>
          </div>

          <div className="card panel-grid">
            <div className="skills-panel">
              <p className="field-label">Matched Skills</p>
              {result.matchedSkills.length === 0 ? (
                <span className="empty-state">No matching skills detected.</span>
              ) : (
                <div className="skills-list">
                  {result.matchedSkills.map((s) => (
                    <span key={s} className="badge badge-success">{s}</span>
                  ))}
                </div>
              )}
            </div>
            <div className="skills-panel">
              <p className="field-label">Missing Skills</p>
              {result.missingSkills.length === 0 ? (
                <span className="empty-state success">
                  {result.score > 0 
                    ? 'Great alignment! All key skills are present.' 
                    : 'No skills extracted from job description. Please ensure the job description contains relevant skills.'}
                </span>
              ) : (
                <div className="skills-list">
                  {result.missingSkills.map((s) => (
                    <span key={s} className="badge badge-missing">{s}</span>
                  ))}
                </div>
              )}
            </div>
          </div>

          <div className="card">
            <p className="section-title">Actionable Tips</p>
            <div className="tip">
              <p style={{ margin: 0, fontWeight: 700, fontSize: '16px', color: '#059669' }}>💡 AI Tip</p>
              <p style={{ margin: '8px 0 0', lineHeight: '1.6', color: '#334155' }}>{result.aiTip}</p>
            </div>
            {result.suggestions.length > 0 && (
              <ul className="suggestions-list">
                {result.suggestions.map((s, idx) => (
                  <li key={idx}>{s}</li>
                ))}
              </ul>
            )}
          </div>

          <div className="card">
            <p className="section-title">Ask a Question</p>
            <p className="field-label" style={{ marginBottom: '12px' }}>Get personalized advice about your resume</p>
            <textarea
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="e.g., What should I add for this data analyst role? How can I highlight my experience better?"
              style={{ minHeight: 100 }}
            />
            <div className="row" style={{ marginTop: 16, alignItems: 'flex-start' }}>
              <button 
                onClick={handleAsk} 
                disabled={!question.trim() || answerLoading}
                className="primary-button"
              >
                {answerLoading ? 'Thinking...' : 'Ask'}
              </button>
            </div>
            {answer && (
              <div className="answer-container">
                <p style={{ margin: '0 0 8px', fontWeight: 600, color: '#059669' }}>Answer:</p>
                <p style={{ margin: 0, lineHeight: '1.6', color: '#334155' }}>{answer}</p>
              </div>
            )}
            {error && <span className="error-text" style={{ marginTop: '12px', display: 'block' }}>{error}</span>}
          </div>
        </>
      )}
    </div>
  );
}

export default App;

