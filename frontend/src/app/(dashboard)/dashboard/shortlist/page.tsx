'use client';

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { shortlistApi } from '@/lib/api';
import { toast } from '@/hooks/use-toast';
import { Bookmark, Trash2 } from 'lucide-react';

export default function ShortlistPage() {
  const queryClient = useQueryClient();

  const { data: items = [], isLoading } = useQuery({
    queryKey: ['shortlist'],
    queryFn: async () => {
      try {
        const res = await shortlistApi.list();
        return Array.isArray(res.data) ? res.data : [];
      } catch {
        return [];
      }
    },
  });

  const removeMutation = useMutation({
    mutationFn: (id: string) => shortlistApi.remove(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['shortlist'] });
      toast({ title: 'Removed from shortlist' });
    },
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Shortlist</h1>
        <p className="text-muted-foreground">Saved jobs you plan to tailor resumes and apply for.</p>
      </div>

      <div className="space-y-4">
        {isLoading ? (
          <p className="text-sm text-muted-foreground">Loading shortlist...</p>
        ) : items.length === 0 ? (
          <Card>
            <CardContent className="py-10 text-center text-muted-foreground">
              <Bookmark className="mx-auto mb-2 h-8 w-8 opacity-50" />
              Your shortlist is empty. Save jobs from the Jobs page.
            </CardContent>
          </Card>
        ) : (
          items.map((item: any) => (
            <Card key={item.id}>
              <CardHeader className="flex flex-row items-start justify-between gap-4 space-y-0">
                <div>
                  <CardTitle className="text-lg">{item.job?.title || `Job #${item.job_id}`}</CardTitle>
                  <CardDescription>{item.job?.company || 'Saved job'}</CardDescription>
                </div>
                <div className="flex items-center gap-2">
                  {item.priority != null && <Badge variant="secondary">Priority {item.priority}</Badge>}
                  <Button variant="ghost" size="sm" onClick={() => removeMutation.mutate(item.id)}>
                    <Trash2 className="mr-1 h-4 w-4 text-destructive" />
                    Remove
                  </Button>
                </div>
              </CardHeader>
              {item.notes && (
                <CardContent>
                  <p className="text-sm text-muted-foreground">{item.notes}</p>
                </CardContent>
              )}
            </Card>
          ))
        )}
      </div>
    </div>
  );
}
