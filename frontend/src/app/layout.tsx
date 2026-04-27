import './globals.css';
import { Toaster } from 'react-hot-toast';

export const metadata = {
  title: 'Resume AI Assistant',
  description: 'Free AI-powered resume optimization and analysis tool',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        {children}
        <Toaster position="top-right" />
      </body>
    </html>
  );
} 