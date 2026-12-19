'use client';

import { useQuery } from '@tanstack/react-query';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import Link from 'next/link';
import { analyticsApi } from '@/lib/api';
import {
  Briefcase,
  Target,
  FileText,
  TrendingUp,
  Users,
  Award,
  ArrowUpRight,
  ClipboardList,
  User,
} from 'lucide-react';
import { cn, formatRelativeTime } from '@/lib/utils';
import { AnalyticsOverview } from '@/types/api';

const statCards = [
  {
    name: 'Jobs Discovered',
    key: 'total_jobs_discovered' as keyof AnalyticsOverview,
    icon: Briefcase,
    color: 'bg-blue-500',
    href: '/dashboard/jobs',
  },
  {
    name: 'Total Matches',
    key: 'total_matches' as keyof AnalyticsOverview,
    icon: Target,
    color: 'bg-purple-500',
    href: '/dashboard/jobs',
  },
  {
    name: 'Avg Match Score',
    key: 'avg_match_score' as keyof AnalyticsOverview,
    icon: TrendingUp,
    color: 'bg-green-500',
    format: (val: number) => `${val.toFixed(1)}%`,
  },
  {
    name: 'Shortlisted',
    key: 'shortlisted_jobs' as keyof AnalyticsOverview,
    icon: ClipboardList,
    color: 'bg-orange-500',
    href: '/dashboard/shortlist',
  },
  {
    name: 'Active Applications',
    key: 'active_applications' as keyof AnalyticsOverview,
    icon: FileText,
    color: 'bg-indigo-500',
    href: '/dashboard/applications',
  },
  {
    name: 'Interviews',
    key: 'interviews_scheduled' as keyof AnalyticsOverview,
    icon: Users,
    color: 'bg-pink-500',
    href: '/dashboard/applications',
  },
  {
    name: 'Offers',
    key: 'offers_received' as keyof AnalyticsOverview,
    icon: Award,
    color: 'bg-emerald-500',
    href: '/dashboard/applications',
  },
];

export default function DashboardPage() {
  const { data: overview, isLoading } = useQuery({
    queryKey: ['analytics', 'overview'],
    queryFn: () => analyticsApi.overview(),
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
          <p className="text-muted-foreground mt-1">
            Overview of your job search progress
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <Button variant="outline" asChild>
            <Link href="/dashboard/jobs?action=discover">Discover Jobs</Link>
          </Button>
          <Button asChild>
            <Link href="/dashboard/profile">Complete Profile</Link>
          </Button>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {statCards.map((stat) => (
          <Card key={stat.key}>
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">{stat.name}</p>
                  <p className="text-3xl font-bold mt-1">
                    {isLoading ? (
                      <span className="animate-pulse bg-muted h-8 w-24 inline-block rounded" />
                    ) : (
                      stat.format
                        ? stat.format(overview?.data[stat.key] as number)
                        : (overview?.data[stat.key] as number).toLocaleString()
                    )}
                  </p>
                  {overview?.data && 'this_week' in overview?.data && stat.key in overview.data && (
                    <p className="text-xs text-green-600 dark:text-green-400 mt-1">
                      +{(overview.data as any)[`${stat.key}_this_week`] || 0} this week
                    </p>
                  )}
                </div>
                <div className={cn('p-3 rounded-full', stat.color)}>
                  <stat.icon className="h-6 w-6 text-white" />
                </div>
              </div>
              {stat.href && !isLoading && (
                <Button
                  variant="ghost"
                  size="sm"
                  className="mt-4 w-full"
                  asChild
                >
                  <Link href={stat.href}>View details →</Link>
                </Button>
              )}
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Quick Actions & Recent Activity */}
      <div className="grid gap-6 lg:grid-cols-2">
        {/* Quick Actions */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              Quick Actions
              <Button variant="ghost" size="sm" asChild>
                <Link href="/dashboard/jobs?action=discover">
                  Discover Jobs
                  <ArrowUpRight className="ml-1 h-4 w-4" />
                </Link>
              </Button>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid gap-3 sm:grid-cols-2">
              <Button
                variant="outline"
                className="h-24 flex flex-col items-start justify-center gap-2"
                asChild
              >
                <Link href="/dashboard/jobs?action=discover">
                  <Briefcase className="h-6 w-6" />
                  <span>Discover New Jobs</span>
                  <span className="text-xs text-muted-foreground">Find matching positions</span>
                </Link>
              </Button>
              <Button
                variant="outline"
                className="h-24 flex flex-col items-start justify-center gap-2"
                asChild
              >
                <Link href="/dashboard/profile">
                  <User className="h-6 w-6" />
                  <span>Update Profile</span>
                  <span className="text-xs text-muted-foreground">Keep your info current</span>
                </Link>
              </Button>
              <Button
                variant="outline"
                className="h-24 flex flex-col items-start justify-center gap-2"
                asChild
              >
                <Link href="/dashboard/resume">
                  <FileText className="h-6 w-6" />
                  <span>Manage Resumes</span>
                  <span className="text-xs text-muted-foreground">Create tailored versions</span>
                </Link>
              </Button>
              <Button
                variant="outline"
                className="h-24 flex flex-col items-start justify-center gap-2"
                asChild
              >
                <Link href="/dashboard/shortlist">
                  <ClipboardList className="h-6 w-6" />
                  <span>Review Shortlist</span>
                  <span className="text-xs text-muted-foreground">Prioritize applications</span>
                </Link>
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Recent Activity */}
        <Card>
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {isLoading ? (
                Array.from({ length: 3 }).map((_, i) => (
                  <div key={i} className="animate-pulse flex items-center space-x-4">
                    <div className="h-10 w-10 rounded-full bg-muted" />
                    <div className="flex-1 space-y-2">
                      <div className="h-4 w-3/4 bg-muted rounded" />
                      <div className="h-3 w-1/2 bg-muted rounded" />
                    </div>
                  </div>
                ))
              ) : (
                <>
                  <div className="flex items-center space-x-4">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full bg-blue-100 dark:bg-blue-900/30">
                      <Briefcase className="h-5 w-5 text-blue-600 dark:text-blue-400" />
                    </div>
                    <div>
                      <p className="text-sm font-medium">Job discovery completed</p>
                      <p className="text-xs text-muted-foreground">Found 24 new matching positions</p>
                    </div>
                    <span className="ml-auto text-xs text-muted-foreground">2 hours ago</span>
                  </div>
                  <div className="flex items-center space-x-4">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full bg-green-100 dark:bg-green-900/30">
                      <Target className="h-5 w-5 text-green-600 dark:text-green-400" />
                    </div>
                    <div>
                      <p className="text-sm font-medium">New high-match jobs found</p>
                      <p className="text-xs text-muted-foreground">5 jobs with 85%+ match score</p>
                    </div>
                    <span className="ml-auto text-xs text-muted-foreground">5 hours ago</span>
                  </div>
                  <div className="flex items-center space-x-4">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full bg-purple-100 dark:bg-purple-900/30">
                      <FileText className="h-5 w-5 text-purple-600 dark:text-purple-400" />
                    </div>
                    <div>
                      <p className="text-sm font-medium">Application submitted</p>
                      <p className="text-xs text-muted-foreground">Senior Software Engineer at TechCorp</p>
                    </div>
                    <span className="ml-auto text-xs text-muted-foreground">Yesterday</span>
                  </div>
                  <div className="flex items-center space-x-4">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full bg-orange-100 dark:bg-orange-900/30">
                      <Award className="h-5 w-5 text-orange-600 dark:text-orange-400" />
                    </div>
                    <div>
                      <p className="text-sm font-medium">Interview scheduled</p>
                      <p className="text-xs text-muted-foreground">Technical interview with StartupXYZ</p>
                    </div>
                    <span className="ml-auto text-xs text-muted-foreground">2 days ago</span>
                  </div>
                </>
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}