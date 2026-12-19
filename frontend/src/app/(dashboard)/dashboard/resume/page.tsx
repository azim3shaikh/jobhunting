'use client';

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { resumeApi } from '@/lib/api';
import { toast } from '@/hooks/use-toast';
import { FileText, Plus, Star, Trash2 } from 'lucide-react';

export default function ResumePage() {
  const queryClient = useQueryClient();
  const [title, setTitle] = useState('');

  const { data: resumes = [], isLoading } = useQuery({
    queryKey: ['resumes'],
    queryFn: async () => {
      try {
        const res = await resumeApi.list();
        return Array.isArray(res.data) ? res.data : [];
      } catch {
        return [];
      }
    },
  });

  const createMutation = useMutation({
    mutationFn: (resumeTitle: string) => resumeApi.create({ title: resumeTitle, content: {} }),
    onSuccess: () => {
      setTitle('');
      queryClient.invalidateQueries({ queryKey: ['resumes'] });
      toast({ title: 'Resume created' });
    },
    onError: () => {
      toast({ variant: 'destructive', title: 'Could not create resume' });
    },
  });

  const setMasterMutation = useMutation({
    mutationFn: (id: string) => resumeApi.setMaster(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['resumes'] });
      toast({ title: 'Master resume updated' });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => resumeApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['resumes'] });
      toast({ title: 'Resume deleted' });
    },
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Resumes</h1>
        <p className="text-muted-foreground">Manage your master resume and job-tailored versions.</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Create New Resume</CardTitle>
          <CardDescription>Start a new resume version to tailor for specific roles.</CardDescription>
        </CardHeader>
        <CardContent>
          <form
            className="flex gap-2"
            onSubmit={(e) => {
              e.preventDefault();
              if (title.trim()) createMutation.mutate(title.trim());
            }}
          >
            <Input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g. Master Software Engineer Resume" />
            <Button type="submit" disabled={createMutation.isPending}>
              <Plus className="mr-1 h-4 w-4" />
              Create
            </Button>
          </form>
        </CardContent>
      </Card>

      <div className="grid gap-4 md:grid-cols-2">
        {isLoading ? (
          <p className="text-sm text-muted-foreground">Loading resumes...</p>
        ) : resumes.length === 0 ? (
          <Card className="md:col-span-2">
            <CardContent className="py-10 text-center text-muted-foreground">
              <FileText className="mx-auto mb-2 h-8 w-8 opacity-50" />
              No resumes yet. Create your first resume above.
            </CardContent>
          </Card>
        ) : (
          resumes.map((resume: any) => (
            <Card key={resume.id}>
              <CardHeader className="flex flex-row items-start justify-between space-y-0">
                <div>
                  <CardTitle className="text-base">{resume.title}</CardTitle>
                  <CardDescription>Version {resume.version || 1}</CardDescription>
                </div>
                {resume.is_master && <Badge>Master</Badge>}
              </CardHeader>
              <CardContent className="flex items-center gap-2">
                {!resume.is_master && (
                  <Button variant="outline" size="sm" onClick={() => setMasterMutation.mutate(resume.id)}>
                    <Star className="mr-1 h-3.5 w-3.5" />
                    Set as Master
                  </Button>
                )}
                <Button variant="ghost" size="sm" onClick={() => deleteMutation.mutate(resume.id)}>
                  <Trash2 className="mr-1 h-3.5 w-3.5 text-destructive" />
                  Delete
                </Button>
              </CardContent>
            </Card>
          ))
        )}
      </div>
    </div>
  );
}
