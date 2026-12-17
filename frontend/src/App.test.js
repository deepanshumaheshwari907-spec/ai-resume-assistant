import { render, screen } from '@testing-library/react';
import App from './App';

test('renders the sandboxed ResumeAI landing page iframe', () => {
  render(<App />);

  const landingFrame = screen.getByTitle(
    'ResumeAI — Application Intelligence'
  );

  expect(landingFrame).toBeInTheDocument();
  expect(landingFrame.getAttribute('src')).toContain(
    '/landing-pages/resumeai.html'
  );
  expect(landingFrame.getAttribute('sandbox')).toContain('allow-scripts');
  expect(landingFrame.getAttribute('sandbox')).toContain('allow-forms');
});
