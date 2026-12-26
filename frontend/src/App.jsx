
import { useState, useEffect } from "react";

import {
  LayoutDashboard,
  FileText,
  UploadCloud,
  Brain,
  Target,
  CheckCircle,
  AlertCircle,
  Loader2,
  Sparkles,
  BriefcaseBusiness,
  Code,
  Trash2,
  RefreshCw,
  History,
  CalendarDays,
  Settings,
  Menu,
  X,
  ArrowUpRight,
  FileCheck,
  Search,
  ChevronRight,
  Zap,
  TrendingUp,
  Download,
} from "lucide-react";

import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [file, setFile] = useState(null);
  const [jobDescription, setJobDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState("");
  const [activeTab, setActiveTab] = useState("overview");
  const [history, setHistory] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [historyError, setHistoryError] = useState("");
  const [mobileMenu, setMobileMenu] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const [downloadingId, setDownloadingId] = useState(null);

  const fetchHistory = async () => {
    setHistoryLoading(true);
    setHistoryError("");

    try {
      const response = await fetch(`${API_URL}/history`);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to load history.");
      }

      setHistory(data.history || []);
    } catch (err) {
      setHistoryError(err.message);
    } finally {
      setHistoryLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  // Download PDF report
  const downloadReport = async (id) => {
    setDownloadingId(id);
    setHistoryError("");
    setError("");

    try {
      const response = await fetch(
        `${API_URL}/history/${id}/report`
      );

      if (!response.ok) {
        let message = "Unable to download PDF report.";

        try {
          const data = await response.json();
          message = data.detail || message;
        } catch {
          // Keep the default error message.
        }

        throw new Error(message);
      }

      const blob = await response.blob();
      const downloadUrl = window.URL.createObjectURL(blob);

      const link = document.createElement("a");
      link.href = downloadUrl;
      link.download = `ResumeAI_Report_${id}.pdf`;

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.setTimeout(() => {
        window.URL.revokeObjectURL(downloadUrl);
      }, 1000);

    } catch (err) {
      setError(err.message);
      setHistoryError(err.message);
    } finally {
      setDownloadingId(null);
    }
  };

  const uploadData = async (endpoint, extraData = {}) => {
    const formData = new FormData();
    formData.append("file", file);

    Object.entries(extraData).forEach(([key, value]) => {
      formData.append(key, value);
    });

    const response = await fetch(`${API_URL}${endpoint}`, {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Something went wrong.");
    }

    return data;
  };

  const handleFileChange = (event) => {
    const selectedFile = event.target.files[0];

    if (!selectedFile) return;

    const extension = selectedFile.name.split(".").pop().toLowerCase();

    if (!["pdf", "docx"].includes(extension)) {
      setError("Please upload a PDF or DOCX file.");
      return;
    }

    if (selectedFile.size > 5 * 1024 * 1024) {
      setError("File size must be less than 5 MB.");
      return;
    }

    setFile(selectedFile);
    setResults(null);
    setError("");
  };

  const analyzeResume = async () => {
    if (!file) {
      setError("Please upload your resume first.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const [ats, skills] = await Promise.all([
        uploadData("/ats-score"),
        uploadData("/extract-skills"),
      ]);

      setResults({
        ats,
        skills,
        job: null,
        semantic: null,
      });

      setActiveTab("overview");
      await fetchHistory();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const matchJob = async () => {
    if (!file) {
      setError("Please upload your resume first.");
      return;
    }

    if (!jobDescription.trim()) {
      setError("Please enter a job description.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const [job, semantic] = await Promise.all([
        uploadData("/match-job", {
          job_description: jobDescription,
        }),
        uploadData("/semantic-match", {
          job_description: jobDescription,
        }),
      ]);

      setResults((previous) => ({
        ...previous,
        job,
        semantic,
      }));

      await fetchHistory();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const deleteHistory = async (id) => {
    const confirmed = window.confirm(
      "Permanently delete this analysis record?"
    );

    if (!confirmed) return;

    try {
      const response = await fetch(`${API_URL}/history/${id}`, {
        method: "DELETE",
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to delete record.");
      }

      setHistory((previous) =>
        previous.filter((item) => item.id !== id)
      );

      if (results?.ats?.analysis_id === id) {
        setResults(null);
      }
    } catch (err) {
      setHistoryError(err.message);
    }
  };

  const resetAll = () => {
    setFile(null);
    setResults(null);
    setJobDescription("");
    setError("");

    const input = document.getElementById("resume-upload");
    if (input) input.value = "";

    const analysisInput = document.getElementById("resume-upload-analysis");
    if (analysisInput) analysisInput.value = "";
  };

  const navigate = (tab) => {
    setActiveTab(tab);
    setMobileMenu(false);
  };

  const ats = results?.ats;
  const skills = results?.skills;
  const job = results?.job;
  const semantic = results?.semantic;

  const filteredHistory = history.filter((item) =>
    item.filename.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const navigation = [
    { id: "overview", label: "Overview", icon: LayoutDashboard },
    { id: "analysis", label: "Resume Analysis", icon: FileCheck },
    { id: "skills", label: "Skills", icon: Code },
    { id: "matching", label: "Job Matching", icon: Target },
    { id: "history", label: "History", icon: History },
  ];

  return (
    <div className="dashboard">

      {/* MOBILE HEADER */}
      <header className="mobile-header">
        <div className="brand">
          <div className="brand-icon"><FileText size={21} /></div>
          <span>Resume<span className="brand-highlight">AI</span></span>
        </div>

        <button
          className="mobile-menu-button"
          onClick={() => setMobileMenu(!mobileMenu)}
        >
          {mobileMenu ? <X /> : <Menu />}
        </button>
      </header>

      {/* SIDEBAR */}
      <aside className={`sidebar ${mobileMenu ? "sidebar-open" : ""}`}>
        <div className="sidebar-brand">
          <div className="brand-icon"><FileText size={22} /></div>
          <span>Resume<span className="brand-highlight">AI</span></span>
        </div>

        <div className="sidebar-label">WORKSPACE</div>

        <nav className="sidebar-nav">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.id}
                className={`nav-item ${activeTab === item.id ? "nav-active" : ""}`}
                onClick={() => navigate(item.id)}
              >
                <Icon size={19} />
                <span>{item.label}</span>
                {activeTab === item.id && (
                  <ChevronRight size={16} className="nav-arrow" />
                )}
              </button>
            );
          })}
        </nav>

        <div className="sidebar-label tools-label">TOOLS</div>

        <button className="nav-item" onClick={() => navigate("analysis")}>
          <UploadCloud size={19} />
          <span>Upload Resume</span>
        </button>

        <div className="sidebar-bottom">
          <div className="sidebar-promo">
            <div className="promo-icon"><Sparkles size={20} /></div>
            <h4>Improve your career</h4>
            <p>Analyze your resume and discover opportunities.</p>
            <button onClick={() => navigate("analysis")}>
              Get started <ArrowUpRight size={15} />
            </button>
          </div>

          <div className="sidebar-footer">
            <div className="avatar">R</div>
            <div>
              <strong>ResumeAI User</strong>
              <span>Personal Workspace</span>
            </div>
            <Settings size={18} />
          </div>
        </div>
      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">

        <header className="topbar">
          <div>
            <span className="breadcrumb">Workspace /</span>
            <strong>
              {navigation.find((item) => item.id === activeTab)?.label || "Overview"}
            </strong>
          </div>

          <div className="topbar-right">
            <span className="system-status">
              <span className="status-dot"></span>
              AI System Online
            </span>

            <div className="topbar-avatar">R</div>
          </div>
        </header>

        <div className="page-content">

          {/* OVERVIEW */}
          {activeTab === "overview" && (
            <>
              <section className="welcome-section">
                <div>
                  <span className="eyebrow">
                    <Sparkles size={14} /> AI POWERED CAREER TOOLS
                  </span>
                  <h1>Build a stronger resume.<br />
                    <span>Get hired smarter.</span>
                  </h1>
                  <p>
                    Your personal AI assistant for resume optimization,
                    skill analysis and job compatibility.
                  </p>

                  <button
                    className="primary-button"
                    onClick={() => navigate("analysis")}
                  >
                    <UploadCloud size={18} />
                    Analyze Your Resume
                    <ArrowUpRight size={17} />
                  </button>
                </div>

                <div className="welcome-graphic">
                  <div className="graphic-circle circle-one"></div>
                  <div className="graphic-circle circle-two"></div>
                  <div className="graphic-document">
                    <FileCheck size={55} />
                    <span>AI</span>
                  </div>
                  <div className="floating-icon floating-one">
                    <Brain size={22} />
                  </div>
                  <div className="floating-icon floating-two">
                    <Target size={22} />
                  </div>
                  <div className="floating-icon floating-three">
                    <TrendingUp size={22} />
                  </div>
                </div>
              </section>

              <section className="overview-stats">
                <div className="overview-stat-card">
                  <div className="overview-stat-top">
                    <div className="stat-icon purple"><FileText /></div>
                    <span className="stat-caption">RESUMES ANALYZED</span>
                  </div>
                  <h2>{history.length}</h2>
                  <p>Total saved records</p>
                </div>

                <div className="overview-stat-card">
                  <div className="overview-stat-top">
                    <div className="stat-icon blue"><Target /></div>
                    <span className="stat-caption">LATEST ATS SCORE</span>
                  </div>
                  <h2>
                    {history.length && history[0].ats_score != null
                      ? `${history[0].ats_score}/100`
                      : "--"}
                  </h2>
                  <p>Resume readiness</p>
                </div>

                <div className="overview-stat-card">
                  <div className="overview-stat-top">
                    <div className="stat-icon green"><Code /></div>
                    <span className="stat-caption">SKILLS DETECTED</span>
                  </div>
                  <h2>
                    {history.length
                      ? history[0].total_skills ?? 0
                      : "--"}
                  </h2>
                  <p>Technical skills found</p>
                </div>

                <div className="overview-stat-card">
                  <div className="overview-stat-top">
                    <div className="stat-icon orange"><Zap /></div>
                    <span className="stat-caption">AI MATCHING</span>
                  </div>
                  <h2>Active</h2>
                  <p>Semantic AI engine</p>
                </div>
              </section>

              <section className="content-grid">
                <div className="panel upload-panel">
                  <div className="panel-heading">
                    <div>
                      <span className="eyebrow">GET STARTED</span>
                      <h2>Analyze your resume</h2>
                      <p>Upload your resume to get started with AI analysis.</p>
                    </div>
                    <div className="heading-icon"><UploadCloud /></div>
                  </div>

                  <label className="upload-dropzone" htmlFor="resume-upload">
                    <div className="upload-cloud"><UploadCloud size={28} /></div>
                    <h3>{file ? file.name : "Drop your resume here"}</h3>
                    <p>
                      {file
                        ? "Your file is ready for analysis."
                        : "Click here to browse your files"}
                    </p>
                    <span>PDF or DOCX · Maximum 5 MB</span>
                    <input
                      id="resume-upload"
                      type="file"
                      accept=".pdf,.docx"
                      onChange={handleFileChange}
                      hidden
                    />
                  </label>

                  {error && (
                    <div className="error-message">
                      <AlertCircle size={17} /> {error}
                    </div>
                  )}

                  <div className="upload-actions">
                    <button
                      className="primary-button"
                      onClick={analyzeResume}
                      disabled={loading || !file}
                    >
                      {loading ? <Loader2 className="spin" /> : <Brain size={18} />}
                      {loading ? "Analyzing..." : "Analyze My Resume"}
                    </button>

                    {file && (
                      <button className="secondary-button" onClick={resetAll}>
                        <Trash2 size={16} /> Remove
                      </button>
                    )}
                  </div>
                </div>

                <div className="panel feature-panel">
                  <div className="panel-heading">
                    <div>
                      <span className="eyebrow">WHAT YOU GET</span>
                      <h2>Smart insights</h2>
                      <p>Everything you need to improve your profile.</p>
                    </div>
                    <div className="heading-icon"><Sparkles /></div>
                  </div>

                  <div className="feature-list">
                    <div className="feature-item">
                      <div className="feature-icon purple"><Target /></div>
                      <div>
                        <strong>ATS Readiness</strong>
                        <p>Evaluate your resume structure and content.</p>
                      </div>
                      <ChevronRight size={18} />
                    </div>

                    <div className="feature-item">
                      <div className="feature-icon blue"><Code /></div>
                      <div>
                        <strong>Skill Detection</strong>
                        <p>Identify your technical skills automatically.</p>
                      </div>
                      <ChevronRight size={18} />
                    </div>

                    <div className="feature-item">
                      <div className="feature-icon green"><BriefcaseBusiness /></div>
                      <div>
                        <strong>Job Compatibility</strong>
                        <p>Compare your resume against job requirements.</p>
                      </div>
                      <ChevronRight size={18} />
                    </div>

                    <div className="feature-item">
                      <div className="feature-icon orange"><Brain /></div>
                      <div>
                        <strong>Semantic AI Matching</strong>
                        <p>Understand contextual job relevance.</p>
                      </div>
                      <ChevronRight size={18} />
                    </div>
                  </div>
                </div>
              </section>

              <HistoryPanel
                history={history}
                loading={historyLoading}
                error={historyError}
                onRefresh={fetchHistory}
                onDelete={deleteHistory}
                onDownload={downloadReport}
                downloadingId={downloadingId}
                onView={() => navigate("history")}
              />
            </>
          )}

          {/* RESUME ANALYSIS */}
          {activeTab === "analysis" && (
            <section className="page-section">
              <div className="page-title">
                <span className="eyebrow">RESUME OPTIMIZATION</span>
                <h1>Resume Analysis</h1>
                <p>Upload your resume and get an instant AI-powered assessment.</p>
              </div>

              <div className="panel analysis-upload-panel">
                <div className="large-upload-icon"><UploadCloud size={34} /></div>
                <h2>Upload your resume</h2>
                <p>Choose a PDF or DOCX file to begin your analysis.</p>

                <label className="upload-dropzone large-dropzone" htmlFor="resume-upload-analysis">
                  <UploadCloud size={30} />
                  <h3>{file ? file.name : "Choose your resume"}</h3>
                  <p>Click to browse files from your computer.</p>
                  <span>PDF or DOCX · Maximum 5 MB</span>
                  <input
                    id="resume-upload-analysis"
                    type="file"
                    accept=".pdf,.docx"
                    hidden
                    onChange={handleFileChange}
                  />
                </label>

                {error && (
                  <div className="error-message">
                    <AlertCircle size={17} /> {error}
                  </div>
                )}

                <div className="upload-actions centered-actions">
                  <button
                    className="primary-button"
                    onClick={analyzeResume}
                    disabled={loading || !file}
                  >
                    {loading ? <Loader2 className="spin" /> : <Brain size={18} />}
                    {loading ? "Analyzing..." : "Analyze My Resume"}
                  </button>

                  {file && (
                    <button className="secondary-button" onClick={resetAll}>
                      Reset
                    </button>
                  )}
                </div>
              </div>

              {ats && (
                <AnalysisResults
                  ats={ats}
                  skills={skills}
                  onDownload={downloadReport}
                  downloadingId={downloadingId}
                />
              )}
            </section>
          )}

          {/* SKILLS */}
          {activeTab === "skills" && (
            <section className="page-section">
              <div className="page-title">
                <span className="eyebrow">YOUR TECHNICAL PROFILE</span>
                <h1>Skills Overview</h1>
                <p>Explore the skills detected in your uploaded resume.</p>
              </div>

              {!skills ? (
                <EmptyState
                  icon={Code}
                  title="No skills detected yet"
                  description="Analyze your resume to see your technical skills here."
                  action={() => navigate("analysis")}
                />
              ) : (
                <div className="panel skills-panel">
                  <div className="skills-total">
                    <div className="stat-icon purple"><Code /></div>
                    <div>
                      <h2>{skills.total_skills} Skills Detected</h2>
                      <p>Across {Object.keys(skills.skills).length} categories</p>
                    </div>
                  </div>

                  <div className="skills-grid">
                    {Object.entries(skills.skills).map(([category, items]) => (
                      <div className="skill-category-card" key={category}>
                        <h3>{category}</h3>
                        <span className="category-count">{items.length} skills</span>
                        <div className="skill-list">
                          {items.map((skill) => (
                            <span className="skill-tag" key={skill}>{skill}</span>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </section>
          )}

          {/* JOB MATCHING */}
          {activeTab === "matching" && (
            <section className="page-section">
              <div className="page-title">
                <span className="eyebrow">CAREER COMPATIBILITY</span>
                <h1>Job Matching</h1>
                <p>Discover how well your resume matches a job description.</p>
              </div>

              {!file ? (
                <EmptyState
                  icon={BriefcaseBusiness}
                  title="Upload your resume first"
                  description="You need an analyzed resume before matching it with a job."
                  action={() => navigate("analysis")}
                />
              ) : (
                <div className="panel matching-panel">
                  <h2>Enter Job Description</h2>
                  <p>Paste the job description you want to compare against.</p>

                  <textarea
                    className="job-textarea"
                    placeholder="Paste the complete job description here..."
                    rows={9}
                    value={jobDescription}
                    onChange={(event) => setJobDescription(event.target.value)}
                  />

                  {error && (
                    <div className="error-message">
                      <AlertCircle size={17} /> {error}
                    </div>
                  )}

                  <button
                    className="primary-button"
                    onClick={matchJob}
                    disabled={loading}
                  >
                    {loading ? <Loader2 className="spin" /> : <Target size={18} />}
                    {loading ? "Matching..." : "Match My Resume"}
                  </button>

                  {job && (
                    <div className="job-results">
                      <div className="job-match-score">
                        <span>KEYWORD COMPATIBILITY</span>
                        <h2>{job.match_percentage}%</h2>
                        <p>
                          {job.total_matched_skills} of {job.total_required_skills} required skills matched
                        </p>
                      </div>

                      <div className="skill-result-group">
                        <h4><CheckCircle size={17} /> Matched Skills</h4>
                        <div className="skill-list">
                          {job.matched_skills.length ? job.matched_skills.map((skill) => (
                            <span className="skill-tag matched" key={skill}>{skill}</span>
                          )) : <p>No matching skills found.</p>}
                        </div>
                      </div>

                      <div className="skill-result-group">
                        <h4><AlertCircle size={17} /> Missing Skills</h4>
                        <div className="skill-list">
                          {job.missing_skills.length ? job.missing_skills.map((skill) => (
                            <span className="skill-tag missing" key={skill}>{skill}</span>
                          )) : <p>No missing skills detected.</p>}
                        </div>
                      </div>

                      {semantic && (
                        <div className="semantic-result">
                          <Sparkles size={24} />
                          <div>
                            <h4>Semantic AI Similarity</h4>
                            <strong>{semantic.semantic_match_percentage}%</strong>
                            <p>{semantic.rating}</p>
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              )}
            </section>
          )}

          {/* HISTORY */}
          {activeTab === "history" && (
            <section className="page-section">
              <div className="page-title">
                <span className="eyebrow">SAVED RECORDS</span>
                <h1>Analysis History</h1>
                <p>View and manage your previously analyzed resumes.</p>
              </div>

              <div className="panel history-page-panel">
                <div className="history-toolbar">
                  <div className="history-search">
                    <Search size={18} />
                    <input
                      type="text"
                      placeholder="Search resume filename..."
                      value={searchTerm}
                      onChange={(event) => setSearchTerm(event.target.value)}
                    />
                  </div>

                  <button
                    className="secondary-button"
                    onClick={fetchHistory}
                    disabled={historyLoading}
                  >
                    <RefreshCw size={16} className={historyLoading ? "spin" : ""} />
                    Refresh
                  </button>
                </div>

                <HistoryPanel
                  history={filteredHistory}
                  loading={historyLoading}
                  error={historyError}
                  onRefresh={fetchHistory}
                  onDelete={deleteHistory}
                  onDownload={downloadReport}
                  downloadingId={downloadingId}
                />
              </div>
            </section>
          )}

          <footer className="dashboard-footer">
            <span>© 2026 ResumeAI. AI-Powered Resume Analysis.</span>
            <span>Built with React, FastAPI & Machine Learning</span>
          </footer>
        </div>
      </main>
    </div>
  );
}

function AnalysisResults({
  ats,
  skills,
  onDownload,
  downloadingId,
}) {
  return (
    <div className="analysis-results">
      <div className="results-header">
        <div>
          <span className="eyebrow">YOUR RESULTS</span>
          <h2>Resume insights</h2>
        </div>

        <div style={{
          display: "flex",
          alignItems: "center",
          gap: "12px",
          flexWrap: "wrap"
        }}>
          <span className="success-label">
            <CheckCircle size={15} /> Analysis Complete
          </span>

          {ats.analysis_id && (
            <button
              className="secondary-button"
              onClick={() => onDownload(ats.analysis_id)}
              disabled={downloadingId === ats.analysis_id}
            >
              {downloadingId === ats.analysis_id ? (
                <Loader2 size={16} className="spin" />
              ) : (
                <Download size={16} />
              )}
              {downloadingId === ats.analysis_id
                ? "Downloading..."
                : "Download PDF"}
            </button>
          )}
        </div>
      </div>

      <div className="result-overview-grid">
        <div className="panel score-panel">
          <span>ATS READINESS SCORE</span>
          <div className="score-circle" style={{
            "--score": `${ats.ats_readiness_score * 3.6}deg`
          }}>
            <div className="score-circle-inner">
              <strong>{ats.ats_readiness_score}</strong>
              <small>out of 100</small>
            </div>
          </div>
          <h3>{ats.rating}</h3>
          <p>Your resume's structural readiness score.</p>
        </div>

        <div className="panel result-metrics">
          <div className="metric-item">
            <div className="stat-icon blue"><Code /></div>
            <div><span>Skills Detected</span><h2>{skills.total_skills}</h2></div>
          </div>
          <div className="metric-item">
            <div className="stat-icon green"><FileCheck /></div>
            <div><span>ATS Assessment</span><h2>{ats.rating}</h2></div>
          </div>
          <div className="metric-item">
            <div className="stat-icon orange"><Sparkles /></div>
            <div><span>Analysis Engine</span><h2>AI Powered</h2></div>
          </div>
        </div>
      </div>

      <div className="panel breakdown-panel">
        <h3>ATS Score Breakdown</h3>
        {Object.entries(ats.breakdown).map(([name, value]) => (
          <div className="breakdown-item" key={name}>
            <div className="breakdown-label">
              <span>{name}</span>
              <strong>{value.score}/{value.maximum}</strong>
            </div>
            <div className="progress-track">
              <div
                className="progress-fill"
                style={{ width: `${(value.score / value.maximum) * 100}%` }}
              />
            </div>
          </div>
        ))}

        <div className="suggestions">
          <h4>Improvement Suggestions</h4>
          {ats.suggestions.length ? ats.suggestions.map((item, index) => (
            <p key={index}><AlertCircle size={16} /> {item}</p>
          )) : (
            <p><CheckCircle size={17} /> No basic structural issues detected.</p>
          )}
        </div>
      </div>

      <div className="panel detected-skills-panel">
        <h3>Detected Technical Skills</h3>
        {Object.entries(skills.skills).map(([category, items]) => (
          <div className="skill-category" key={category}>
            <h4>{category}</h4>
            <div className="skill-list">
              {items.map((skill) => (
                <span className="skill-tag" key={skill}>{skill}</span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function HistoryPanel({
  history,
  loading,
  error,
  onRefresh,
  onDelete,
  onDownload,
  downloadingId,
  onView,
}) {
  return (
    <section className="history-section">
      <div className="history-heading">
        <div>
          <span className="eyebrow">SAVED RECORDS</span>
          <h2><History size={22} /> Recent Analyses</h2>
          <p>Your previously analyzed resumes.</p>
        </div>

        <div className="history-heading-actions">
          <button
            className="secondary-button"
            onClick={onRefresh}
            disabled={loading}
          >
            <RefreshCw size={16} className={loading ? "spin" : ""} />
            Refresh
          </button>

          {onView && (
            <button className="view-all-button" onClick={onView}>
              View all <ArrowUpRight size={15} />
            </button>
          )}
        </div>
      </div>

      <div className="history-count">
        Total saved analyses: <strong>{history.length}</strong>
      </div>

      {error && (
        <div className="error-message">
          <AlertCircle size={17} /> {error}
        </div>
      )}

      {loading ? (
        <div className="empty-state">
          <Loader2 className="spin" size={27} />
          <p>Loading history...</p>
        </div>
      ) : history.length === 0 ? (
        <div className="empty-state">
          <History size={32} />
          <h3>No saved analyses yet</h3>
          <p>Analyze a resume to see its history here.</p>
        </div>
      ) : (
        <div className="history-list">
          {history.map((item) => (
            <div className="history-card" key={item.id}>
              <div className="history-file-icon"><FileText size={22} /></div>

              <div className="history-details">
                <h3>{item.filename}</h3>
                <p><CalendarDays size={14} />
                  {item.created_at
                    ? new Date(item.created_at).toLocaleString()
                    : "Date unavailable"}
                </p>
                <div className="history-meta">
                  <span>ATS: <strong>{item.ats_score ?? "--"}/100</strong></span>
                  <span>Skills: <strong>{item.total_skills ?? 0}</strong></span>
                  <span>Job match: <strong>{item.keyword_match != null ? `${item.keyword_match}%` : "--"}</strong></span>
                </div>
              </div>

              <div className="history-actions">
                <button
                  className="secondary-button download-report-button"
                  onClick={() => onDownload(item.id)}
                  disabled={downloadingId === item.id}
                  title="Download PDF report"
                >
                  {downloadingId === item.id ? (
                    <Loader2 size={16} className="spin" />
                  ) : (
                    <Download size={16} />
                  )}
                  {downloadingId === item.id ? "Downloading..." : "PDF Report"}
                </button>

                <button
                  className="delete-history-button"
                  onClick={() => onDelete(item.id)}
                  title="Delete analysis"
                >
                  <Trash2 size={17} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}

function EmptyState({ icon: Icon, title, description, action }) {
  return (
    <div className="panel empty-page-state">
      <div className="empty-page-icon"><Icon size={30} /></div>
      <h2>{title}</h2>
      <p>{description}</p>
      <button className="primary-button" onClick={action}>
        Get Started <ArrowUpRight size={16} />
      </button>
    </div>
  );
}

export default App;
