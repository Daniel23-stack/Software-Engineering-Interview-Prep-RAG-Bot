# Frontend - Interview Prep RAG Bot

Next.js frontend for the Interview Prep RAG Bot application.

## Setup

1. Install dependencies:
```bash
npm install
```

2. Create `.env.local` file:
```bash
cp .env.example .env.local
```

3. Set backend API URL:
```
NEXT_PUBLIC_BACKEND_API_URL=http://localhost:8000
```

4. Run development server:
```bash
npm run dev
```

Visit `http://localhost:3000` to see the application.

## Project Structure

- `src/app/` - Next.js App Router pages
- `src/components/` - React components
- `src/lib/` - Utilities and API clients
- `src/types/` - TypeScript type definitions

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm start` - Start production server
- `npm run lint` - Run ESLint

