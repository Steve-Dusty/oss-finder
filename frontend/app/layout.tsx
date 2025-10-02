import "./globals.css";
import { ReactNode } from "react";
import { CopilotKit } from "@copilotkit/react-core";

export const metadata = {
  title: "OSS Finder - Find Open Source Repositories",
  description: "Upload your project documentation and find matching open source repositories using AI-powered semantic search",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        {/* CopilotKit connects to our PydanticAI backend with RAG tools */}
        <CopilotKit runtimeUrl="http://localhost:8000/api/copilotkit" agent="project_assistant">
          {children}
        </CopilotKit>
      </body>
    </html>
  );
}