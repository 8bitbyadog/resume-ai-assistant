'use client';

import { useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { ArrowUpTrayIcon, DocumentTextIcon } from '@heroicons/react/24/outline';
import toast from 'react-hot-toast';

export default function Home() {
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysis, setAnalysis] = useState<any>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const onDrop = async (acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (!file) return;

    setIsAnalyzing(true);
    setErrorMessage(null);
    const formData = new FormData();
    formData.append('file', file);

    try {
      console.log('Uploading file:', file.name, file.type, file.size);
      
      const response = await fetch('http://localhost:8000/api/analyze', {
        method: 'POST',
        body: formData,
      });

      console.log('Response status:', response.status);
      
      if (!response.ok) {
        const errorData = await response.text();
        console.error('Error response:', errorData);
        throw new Error(`Analysis failed: ${response.status} ${errorData}`);
      }
      
      const data = await response.json();
      console.log('Analysis data:', data);
      setAnalysis(data);
      toast.success('Resume analyzed successfully!');
    } catch (error: any) {
      const errorMsg = error.message || 'Failed to analyze resume. Please try again.';
      setErrorMessage(errorMsg);
      toast.error(errorMsg);
      console.error('Upload error:', error);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/msword': ['.doc'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'], // Add support for text files for testing
    },
    maxFiles: 1,
  });

  return (
    <main className="min-h-screen bg-gradient-to-b from-gray-50 to-gray-100">
      <div className="container mx-auto px-4 py-12">
        <h1 className="text-4xl font-bold text-center text-gray-900 mb-8">
          Resume AI Assistant
        </h1>
        
        <div className="max-w-3xl mx-auto">
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer transition-colors
              ${isDragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300 hover:border-blue-400'}`}
          >
            <input {...getInputProps()} />
            <ArrowUpTrayIcon className="mx-auto h-12 w-12 text-gray-400" />
            <p className="mt-4 text-lg text-gray-600">
              {isDragActive
                ? 'Drop your resume here'
                : 'Drag and drop your resume, or click to select'}
            </p>
            <p className="mt-2 text-sm text-gray-500">
              Supports PDF, DOC, DOCX, and TXT files
            </p>
          </div>

          {errorMessage && (
            <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg">
              <p className="text-red-700">{errorMessage}</p>
            </div>
          )}

          {isAnalyzing && (
            <div className="mt-8 text-center">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto"></div>
              <p className="mt-4 text-gray-600">Analyzing your resume...</p>
            </div>
          )}

          {analysis && (
            <div className="mt-8 space-y-6">
              <div className="bg-white rounded-lg shadow-lg p-6">
                <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                  Analysis Results
                </h2>
                
                <div className="grid grid-cols-2 gap-4 mb-6">
                  <div className="bg-blue-50 rounded-lg p-4">
                    <h3 className="text-lg font-medium text-blue-900">Overall Score</h3>
                    <p className="text-3xl font-bold text-blue-600">{analysis.score}%</p>
                  </div>
                  <div className="bg-green-50 rounded-lg p-4">
                    <h3 className="text-lg font-medium text-green-900">ATS Score</h3>
                    <p className="text-3xl font-bold text-green-600">{analysis.ats_score}%</p>
                  </div>
                </div>

                <div className="space-y-4">
                  <div>
                    <h3 className="text-lg font-medium text-gray-900 mb-2">Suggestions</h3>
                    <ul className="list-disc list-inside space-y-2">
                      {analysis.suggestions.map((suggestion: string, index: number) => (
                        <li key={index} className="text-gray-600">{suggestion}</li>
                      ))}
                    </ul>
                  </div>

                  <div>
                    <h3 className="text-lg font-medium text-gray-900 mb-2">Industry-Specific Tips</h3>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                      {Object.entries(analysis.industry_specific).map(([industry, tips]: [string, any]) => (
                        <div key={industry} className="bg-gray-50 rounded-lg p-4">
                          <h4 className="font-medium text-gray-900 capitalize">{industry}</h4>
                          <ul className="mt-2 space-y-1">
                            {tips.map((tip: string, index: number) => (
                              <li key={index} className="text-sm text-gray-600">{tip}</li>
                            ))}
                          </ul>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </main>
  );
} 