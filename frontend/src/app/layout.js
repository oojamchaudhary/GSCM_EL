import './globals.css';
import { AuthProvider } from '@/lib/auth';

export const metadata = {
  title: 'AI Supplier Selection System',
  description: 'AI-powered supplier evaluation, ranking and selection platform',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}
