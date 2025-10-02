"use client";

import { useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { Upload, FileText, Loader2, CheckCircle2, XCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";

interface UploadedFile {
  name: string;
  status: 'uploading' | 'processing' | 'completed' | 'error';
  progress: number;
  error?: string;
}

export default function Home() {
  const router = useRouter();
  const [files, setFiles] = useState<UploadedFile[]>([]);
  const [isDragging, setIsDragging] = useState(false);

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const uploadAndProcessFile = async (file: File) => {
    const fileName = file.name;
    
    // Add file to list with uploading status
    setFiles(prev => [...prev, { 
      name: fileName, 
      status: 'uploading', 
      progress: 0 
    }]);

    try {
      // Upload file
      const formData = new FormData();
      formData.append('file', file);

      const uploadResponse = await fetch('http://localhost:8000/api/upload-pdf', {
        method: 'POST',
        body: formData,
      });

      if (!uploadResponse.ok) {
        throw new Error('Upload failed');
      }

      const uploadData = await uploadResponse.json();
      
      // Update to processing status
      setFiles(prev => prev.map(f => 
        f.name === fileName 
          ? { ...f, status: 'processing', progress: 50 } 
          : f
      ));

      // Process file
      const processResponse = await fetch('http://localhost:8000/api/process-pdf', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ filename: uploadData.filename }),
      });

      if (!processResponse.ok) {
        throw new Error('Processing failed');
      }

      // Update to completed status
      setFiles(prev => prev.map(f => 
        f.name === fileName 
          ? { ...f, status: 'completed', progress: 100 } 
          : f
      ));

      // Auto-redirect after a short delay to show completion state
      setTimeout(() => {
        router.push('/analysis');
      }, 1500);

    } catch (error) {
      setFiles(prev => prev.map(f => 
        f.name === fileName 
          ? { 
              ...f, 
              status: 'error', 
              progress: 0,
              error: error instanceof Error ? error.message : 'Unknown error'
            } 
          : f
      ));
    }
  };

  const handleDrop = useCallback(async (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);

    const droppedFiles = Array.from(e.dataTransfer.files);
    const pdfFiles = droppedFiles.filter(file => file.type === 'application/pdf');

    for (const file of pdfFiles) {
      await uploadAndProcessFile(file);
    }
  }, []);

  const handleFileInput = useCallback(async (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFiles = e.target.files;
    if (!selectedFiles) return;

    const pdfFiles = Array.from(selectedFiles).filter(file => file.type === 'application/pdf');

    for (const file of pdfFiles) {
      await uploadAndProcessFile(file);
    }
  }, []);

  const hasCompletedFiles = files.some(f => f.status === 'completed');

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 dark:from-slate-950 dark:to-slate-900 p-8">
      <div className="max-w-4xl mx-auto space-y-8">
        {/* Header */}
        <div className="text-center space-y-2">
          <h1 className="text-4xl font-bold tracking-tight">OSS Finder</h1>
          <p className="text-muted-foreground">Upload your project documentation to find matching open source repositories</p>
        </div>

        {/* Upload Area */}
        <Card>
          <CardHeader>
            <CardTitle>Upload Project Documentation</CardTitle>
            <CardDescription>
              Drag and drop PDF files or click to browse. We'll analyze your project and find relevant repositories.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
              className={`
                border-2 border-dashed rounded-lg p-12 text-center transition-colors
                ${isDragging 
                  ? 'border-primary bg-primary/5' 
                  : 'border-muted-foreground/25 hover:border-primary/50'
                }
              `}
            >
              <div className="flex flex-col items-center space-y-4">
                <div className="rounded-full bg-primary/10 p-4">
                  <Upload className="h-8 w-8 text-primary" />
                </div>
                <div className="space-y-2">
                  <p className="text-sm font-medium">
                    {isDragging ? 'Drop your PDFs here' : 'Drag & drop PDF files here'}
                  </p>
                  <p className="text-xs text-muted-foreground">or</p>
                </div>
                <label htmlFor="file-upload">
                  <Button asChild>
                    <span>
                      Browse Files
                      <input
                        id="file-upload"
                        type="file"
                        multiple
                        accept="application/pdf"
                        className="hidden"
                        onChange={handleFileInput}
                      />
                    </span>
                  </Button>
                </label>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* File List */}
        {files.length > 0 && (
          <Card>
            <CardHeader>
              <CardTitle>Processing Status</CardTitle>
              <CardDescription>Track the progress of your uploaded files</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {files.map((file, index) => (
                <div key={index} className="space-y-2">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      <FileText className="h-5 w-5 text-muted-foreground" />
                      <span className="text-sm font-medium">{file.name}</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      {file.status === 'uploading' && (
                        <>
                          <Loader2 className="h-4 w-4 animate-spin text-blue-500" />
                          <Badge variant="secondary">Uploading</Badge>
                        </>
                      )}
                      {file.status === 'processing' && (
                        <>
                          <Loader2 className="h-4 w-4 animate-spin text-yellow-500" />
                          <Badge variant="secondary">Processing</Badge>
                        </>
                      )}
                      {file.status === 'completed' && (
                        <>
                          <CheckCircle2 className="h-4 w-4 text-green-500" />
                          <Badge>Completed</Badge>
                        </>
                      )}
                      {file.status === 'error' && (
                        <>
                          <XCircle className="h-4 w-4 text-red-500" />
                          <Badge variant="destructive">Error</Badge>
                        </>
                      )}
                    </div>
                  </div>
                  {file.status !== 'error' && <Progress value={file.progress} />}
                  {file.error && (
                    <p className="text-xs text-red-500">{file.error}</p>
                  )}
                </div>
              ))}
            </CardContent>
          </Card>
        )}

        {/* Navigate to Analysis */}
        {hasCompletedFiles && (
          <Card className="border-primary/50 bg-primary/5">
            <CardContent className="flex items-center justify-between py-6">
              <div>
                <p className="font-medium">Ready to analyze!</p>
                <p className="text-sm text-muted-foreground">Your project has been processed and is ready for repository matching</p>
              </div>
              <Button onClick={() => router.push('/analysis')}>
                View Analysis
              </Button>
            </CardContent>
          </Card>
        )}
      </div>
    </main>
  );
}