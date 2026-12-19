import Link from 'next/link';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Briefcase, Target, FileText, Zap, Shield, Users, ArrowRight } from 'lucide-react';

const features = [
  {
    icon: Target,
    title: 'AI-Powered Matching',
    description: 'Advanced LLMs analyze job descriptions and match them against your verified skills and experience with explainable scoring.',
  },
  {
    icon: Briefcase,
    title: 'Automated Job Discovery',
    description: 'Continuously discovers jobs from multiple sources including LinkedIn, Indeed, and company career pages.',
  },
  {
    icon: FileText,
    title: 'Smart Resume Generation',
    description: 'Automatically generates tailored resumes for each application using only your verified facts.',
  },
  {
    icon: Zap,
    title: 'Application Automation',
    description: 'One-click application submission with approval workflow - never submit without your explicit consent.',
  },
  {
    icon: Shield,
    title: 'Privacy First',
    description: 'Your data stays yours. Local LLM inference via Ollama, secure Supabase backend, no third-party AI APIs.',
  },
  {
    icon: Users,
    title: 'Full Application Tracking',
    description: 'Complete pipeline from discovery to offer with timeline, notifications, and analytics dashboard.',
  },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-background">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-50 border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex h-16 items-center justify-between">
            <div className="flex items-center space-x-2">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary text-primary-foreground">
                <Briefcase className="h-5 w-5" />
              </div>
              <span className="font-semibold text-xl">JobAgent</span>
            </div>
            <div className="flex items-center space-x-4">
              <Link href="#features" className="text-sm font-medium text-muted-foreground hover:text-foreground">
                Features
              </Link>
              <Link href="/login" className="text-sm font-medium text-muted-foreground hover:text-foreground">
                Sign In
              </Link>
              <Button asChild size="sm">
                <Link href="/register">Get Started</Link>
              </Button>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative pt-32 pb-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto text-center">
          <div className="space-y-6">
            <Badge variant="secondary" className="text-sm px-3 py-1">
              AI-Powered Job Search Assistant
            </Badge>
            <h1 className="text-5xl sm:text-6xl font-bold tracking-tight">
              Your Personal{' '}
              <span className="text-primary">AI Job Agent</span>
            </h1>
            <p className="text-xl text-muted-foreground max-w-3xl mx-auto">
              Automate job discovery, get AI-powered matching scores, generate tailored resumes,
              and track applications - all while maintaining full control and privacy.
            </p>
            <div className="flex items-center justify-center gap-4 pt-4">
              <Button size="lg" asChild>
                <Link href="/register">
                  Start Free
                  <ArrowRight className="ml-2 h-5 w-5" />
                </Link>
              </Button>
              <Button variant="outline" size="lg" asChild>
                <Link href="#features">Learn More</Link>
              </Button>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-20 px-4 sm:px-6 lg:px-8 bg-muted/30">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl sm:text-4xl font-bold tracking-tight">
              Everything you need to land your dream job
            </h2>
            <p className="text-muted-foreground mt-4 max-w-2xl mx-auto">
              Built for job seekers who want to leverage AI without sacrificing privacy or control.
            </p>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature) => (
              <Card key={feature.title} className="h-full">
                <CardContent className="p-6">
                  <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-primary/10 text-primary mb-4">
                    <feature.icon className="h-6 w-6" />
                  </div>
                  <h3 className="text-lg font-semibold mb-2">{feature.title}</h3>
                  <p className="text-muted-foreground">{feature.description}</p>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl sm:text-4xl font-bold tracking-tight">
              How it works
            </h2>
          </div>
          <div className="grid md:grid-cols-4 gap-8">
            {[
              { step: '01', title: 'Create Profile', desc: 'Add your skills, experience, education, and preferences. All data stays private.' },
              { step: '02', title: 'Discover Jobs', desc: 'AI searches multiple sources daily and finds positions matching your criteria.' },
              { step: '03', title: 'Get Matched', desc: 'Receive explainable match scores with skill gap analysis for each opportunity.' },
              { step: '04', title: 'Apply & Track', desc: 'Generate tailored resumes, submit with one click, and track every application.' },
            ].map((item) => (
              <div key={item.step} className="relative">
                <div className="absolute left-1/2 -translate-x-1/2 top-0 w-12 h-12 rounded-full bg-primary/10 flex items-center justify-center text-primary font-bold text-lg">
                  {item.step}
                </div>
                <div className="pt-16 text-center">
                  <h3 className="text-lg font-semibold mb-2">{item.title}</h3>
                  <p className="text-muted-foreground">{item.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20 px-4 sm:px-6 lg:px-8 bg-primary">
        <div className="max-w-3xl mx-auto text-center">
          <h2 className="text-3xl sm:text-4xl font-bold text-primary-foreground">
            Ready to accelerate your job search?
          </h2>
          <p className="text-primary-foreground/80 mt-4">
            Join hundreds of job seekers using AI to find better opportunities faster.
          </p>
          <div className="mt-8">
            <Button size="lg" variant="secondary" asChild className="w-full sm:w-auto">
              <Link href="/register">Get Started Free</Link>
            </Button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-12 px-4 sm:px-6 lg:px-8 border-t">
        <div className="max-w-7xl mx-auto">
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <div className="flex items-center space-x-2">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary text-primary-foreground">
                <Briefcase className="h-5 w-5" />
              </div>
              <span className="font-semibold">JobAgent</span>
            </div>
            <p className="text-sm text-muted-foreground">
              Built with Next.js, FastAPI, Ollama, and Supabase. Privacy-first job search automation.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}