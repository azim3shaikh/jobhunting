'use client';

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { jobsApi, shortlistApi } from '@/lib/api';
import { toast } from '@/hooks/use-toast';
import { Briefcase, Search, BookmarkPlus, Sparkles } from 'lucide-react';

export default function JobsPage() {
  const queryClient = useQueryClient();
  const [search, setSearch] = useState('');

  const { data: jobs = [], isLoading } = useQuery({
    queryKey: ['jobs', search],
    queryFn: async () => {
      try {
        const res = await jobsApi.search({ q: search || undefined, limit: 25 });
        return Array.isArray(res.data) ? res.data : res.data?.items || [];
      } catch {
        return [];
      }
    },
  });

  const discoverMutation = useMutation({
    mutationFn: () => jobsApi.discover(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['jobs'] });
      toast({ title: 'Job discovery started', description: 'Searching configured job sources.' });
    },
    onError: () => {
      toast({ variant: 'destructive', title: 'Discovery failed', description: 'Could not start job discovery.' });
    },
  });

  const shortlistMutation = useMutation({
    mutationFn: (jobId: string) => shortlistApi.add({ job_id: jobId }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['shortlist'] });
      toast({ title: 'Added to shortlist' });
    },
    onError: () => {
      toast({ variant: 'destructive', title: 'Could not shortlist job' });
    },
  });

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Jobs</h1>
          <p className="text-muted-foreground">Browse discovered jobs and shortlist the ones you want to apply to.</p>
        </div>
        <Button onClick={() => discoverMutation.mutate()} disabled={discoverMutation.isPending}>
          <Sparkles className="mr-2 h-4 w-4" />
          {discoverMutation.isPending ? 'Discovering...' : 'Discover Jobs'}
        </Button>
      </div>

      <div className="relative">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          className="pl-9"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search jobs by title, company, or keyword..."
        />
      </div>

      <div className="space-y-4">
        {isLoading ? (
          <p className="text-sm text-muted-foreground">Loading jobs...</p>
        ) : jobs.length === 0 ? (
          <Card>
            <CardContent className="py-10 text-center text-muted-foreground">
              <Briefcase className="mx-auto mb-2 h-8 w-8 opacity-50" />
              No jobs found yet. Click &ldquo;Discover Jobs&rdquo; to fetch new listings.
            </CardContent>
          </Card>
        ) : (
          jobs.map((job: any) => (
            <Card key={job.id}>
              <CardHeader className="flex flex-row items-start justify-between gap-4 space-y-0">
                <div>
                  <CardTitle className="text-lg">{job.title}</CardTitle>
                  <CardDescription>
                    {job.company} {job.location ? `• ${job.location}` : ''}
                  </CardDescription>
                </div>
                <div className="flex items-center gap-2">
                  {job.source && <Badge variant="secondary">{job.source}</Badge>}
                  <Button variant="outline" size="sm" onClick={() => shortlistMutation.mutate(job.id)}>
                    <BookmarkPlus className="mr-1 h-4 w-4" />
                    Shortlist
                  </Button>
                </div>
              </CardHeader>
              {job.description && (
                <CardContent>
                  <p className="line-clamp-3 text-sm text-muted-foreground">{job.description}</p>
                </CardContent>
              )}
            </Card>
          ))
        )}
      </div>
    </div>
  );
}
