"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { ArrowLeft, Github, Star, GitFork, ExternalLink, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { CopilotSidebar } from "@copilotkit/react-ui";
import "@copilotkit/react-ui/styles.css";

interface Repository {
  name: string;
  url: string;
  stars: number;
  forks: number;
  description: string;
  topics: string[];
  language: string;
  relevance_score?: number;
  match_reasons?: string[];
}

export default function AnalysisPage() {
  const router = useRouter();
  const [repositories, setRepositories] = useState<Repository[]>([]);
  const [projectSummary, setProjectSummary] = useState<string>("");
  const [projectDomain, setProjectDomain] = useState<string>("");
  const [searchQueries, setSearchQueries] = useState<string[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // Fetch repositories from backend
    const fetchRepositories = async () => {
      try {
        const response = await fetch('http://localhost:8000/api/repositories');
        
        if (!response.ok) {
          throw new Error('Failed to fetch repositories');
        }
        
        const data = await response.json();
        setRepositories(data.repositories || []);
        setProjectSummary(data.project_summary || "");
        setProjectDomain(data.project_domain || "");
        setSearchQueries(data.search_queries || []);
        setIsLoading(false);
      } catch (err) {
        console.error('Error fetching repositories:', err);
        setError(err instanceof Error ? err.message : 'Unknown error');
        setIsLoading(false);
      }
    };

    fetchRepositories();
  }, []);

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 dark:from-slate-950 dark:to-slate-900 p-8">
      <div className="max-w-6xl mx-auto space-y-8">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div className="space-y-2">
            <Button
              variant="ghost"
              onClick={() => router.push('/')}
              className="mb-2"
            >
              <ArrowLeft className="h-4 w-4 mr-2" />
              Back to Upload
            </Button>
            <h1 className="text-4xl font-bold tracking-tight">Repository Analysis</h1>
            <p className="text-muted-foreground">
              Matching open source repositories based on your project documentation
            </p>
          </div>
        </div>

        {/* Repository List */}
        {error && (
          <Card className="border-red-500/50 bg-red-50 dark:bg-red-950/20">
            <CardContent className="py-6">
              <div className="text-center space-y-2">
                <p className="text-sm text-red-600 dark:text-red-400">{error}</p>
                <Button onClick={() => window.location.reload()} variant="outline" size="sm">
                  Retry
                </Button>
              </div>
            </CardContent>
          </Card>
        )}

        {!error && isLoading && (
          <Card>
            <CardContent className="flex items-center justify-center py-12">
              <div className="text-center space-y-4">
                <Loader2 className="h-8 w-8 animate-spin mx-auto text-primary" />
                <p className="text-sm text-muted-foreground">Analyzing your project and finding repositories...</p>
              </div>
            </CardContent>
          </Card>
        )}

        {!error && !isLoading && repositories.length > 0 && (
          <>
            {/* AI Project Analysis */}
            {projectSummary && (
              <Card className="border-blue-500/50 bg-blue-50 dark:bg-blue-950/20">
                <CardHeader>
                  <CardTitle className="flex items-center space-x-2">
                    <span>🤖</span>
                    <span>AI Project Analysis</span>
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <p className="text-sm font-semibold text-muted-foreground mb-1">Project Goal:</p>
                    <p className="text-base">{projectSummary}</p>
                  </div>
                  {projectDomain && (
                    <div>
                      <p className="text-sm font-semibold text-muted-foreground mb-1">Domain:</p>
                      <Badge variant="secondary">{projectDomain}</Badge>
                    </div>
                  )}
                  {searchQueries.length > 0 && (
                    <div>
                      <p className="text-sm font-semibold text-muted-foreground mb-2">Search Queries Used:</p>
                      <div className="flex flex-wrap gap-2">
                        {searchQueries.map((query, idx) => (
                          <Badge key={idx} variant="outline" className="text-xs">
                            {query}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  )}
                </CardContent>
              </Card>
            )}

            {/* Results Summary */}
            <Card className="border-primary/50 bg-primary/5">
              <CardContent className="py-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-lg font-semibold">Found {repositories.length} matching repositories</p>
                    <p className="text-sm text-muted-foreground">AI-powered description matching finds solutions, not just tools</p>
                  </div>
                  <Badge variant="default" className="text-lg px-4 py-2">
                    {repositories.length} matches
                  </Badge>
                </div>
              </CardContent>
            </Card>

            {/* Repository Cards */}
            <div className="grid gap-6">
              {repositories.map((repo, index) => (
                <Card key={index} className="hover:shadow-lg hover:border-primary/50 transition-all duration-200">
                  <CardHeader>
                    <div className="flex items-start justify-between">
                      <div className="space-y-2 flex-1">
                        <div className="flex items-center space-x-2">
                          <CardTitle className="flex items-center space-x-2">
                            <Github className="h-5 w-5 text-primary" />
                            <span className="text-xl">{repo.name}</span>
                          </CardTitle>
                          {repo.relevance_score && (
                            <Badge variant="default" className="ml-auto">
                              {Math.round(repo.relevance_score * 100)}% match
                            </Badge>
                          )}
                        </div>
                        <CardDescription className="text-base">{repo.description}</CardDescription>
                      </div>
                      <Button variant="outline" size="sm" asChild className="ml-4">
                        <a href={repo.url} target="_blank" rel="noopener noreferrer">
                          <ExternalLink className="h-4 w-4 mr-2" />
                          View
                        </a>
                      </Button>
                    </div>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    {/* Stats */}
                    <div className="flex items-center space-x-6 text-sm text-muted-foreground">
                      <div className="flex items-center space-x-1">
                        <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
                        <span className="font-medium">{repo.stars.toLocaleString()}</span>
                      </div>
                      <div className="flex items-center space-x-1">
                        <GitFork className="h-4 w-4" />
                        <span className="font-medium">{repo.forks.toLocaleString()}</span>
                      </div>
                      <Badge variant="secondary" className="font-semibold">{repo.language}</Badge>
                    </div>

                    {/* Topics */}
                    {repo.topics && repo.topics.length > 0 && (
                      <div className="flex flex-wrap gap-2">
                        {repo.topics.slice(0, 8).map((topic, topicIndex) => (
                          <Badge key={topicIndex} variant="outline" className="text-xs">
                            {topic}
                          </Badge>
                        ))}
                        {repo.topics.length > 8 && (
                          <Badge variant="outline" className="text-xs">
                            +{repo.topics.length - 8} more
                          </Badge>
                        )}
                      </div>
                    )}

                    {/* Match Reasons */}
                    {repo.match_reasons && repo.match_reasons.length > 0 && (
                      <div className="mt-4 pt-4 border-t space-y-2">
                        <p className="text-sm font-semibold text-primary">Why this matches your project:</p>
                        <ul className="space-y-1.5">
                          {repo.match_reasons.map((reason, reasonIndex) => (
                            <li key={reasonIndex} className="text-sm flex items-start">
                              <span className="text-primary mr-2 mt-0.5">✓</span>
                              <span className="text-muted-foreground">{reason}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </CardContent>
                </Card>
              ))}
            </div>
          </>
        )}

        {!isLoading && !error && repositories.length === 0 && (
          <Card>
            <CardContent className="flex items-center justify-center py-16">
              <div className="text-center space-y-4">
                <Github className="h-16 w-16 mx-auto text-muted-foreground/50" />
                <div className="space-y-2">
                  <p className="text-lg font-semibold">No repositories found yet</p>
                  <p className="text-sm text-muted-foreground max-w-md">
                    Upload your project documentation to find matching open source repositories.
                    Our AI will analyze your project and suggest relevant repositories.
                  </p>
                </div>
                <Button onClick={() => router.push('/')} className="mt-4">
                  Upload Project Documentation
                </Button>
              </div>
            </CardContent>
          </Card>
        )}
      </div>

      {/* CopilotKit Sidebar with RAG */}
      <CopilotSidebar
        labels={{
          title: "Project Assistant (RAG)",
          initial: repositories.length > 0 
            ? `Hi! I found ${repositories.length} repositories that match your project. I have RAG access to your uploaded PDF and can answer questions about:\n\n• Your project documentation\n• Repository comparisons\n• Technology recommendations\n• Implementation guidance\n\nTry asking: "What are the key technologies in my project?" or "Which repository best matches my needs?"`
            : "Hi! I have RAG access to your project documentation. Ask me anything about your uploaded files, technology choices, or implementation details!",
        }}
        instructions={`You are an expert project assistant with RAG (Retrieval-Augmented Generation) access to the user's uploaded project documentation. You have access to semantic search tools to answer questions about their project.

AVAILABLE RAG TOOLS:
- search_pdf_content: Search the uploaded PDF content semantically
- list_uploaded_documents: See what documents are available
- search_specific_document: Search within a specific document
- answer_complex_question: Multi-hop reasoning across documents

CURRENT REPOSITORIES FOUND: ${repositories.length}
${repositories.map((repo, idx) => `${idx + 1}. ${repo.name} (${repo.language}) - ${repo.description}`).join('\n')}

YOUR CAPABILITIES:
1. Answer questions about the uploaded project documentation using semantic search
2. Explain technical concepts and technologies mentioned in the PDFs
3. Compare and recommend repositories based on the project needs
4. Provide implementation guidance and best practices
5. Reference specific sections from the uploaded documents with citations

INSTRUCTIONS:
- Always use your RAG tools to search the PDF content when answering questions about the project
- Provide specific quotes and citations from the documents when possible
- Be technical and precise when discussing repository choices
- Compare repositories based on the actual project requirements found in the PDFs
- If you don't find relevant information in the documents, say so clearly

Reference repositories by name and explain WHY they match based on the project documentation.`}
      />
    </main>
  );
}
