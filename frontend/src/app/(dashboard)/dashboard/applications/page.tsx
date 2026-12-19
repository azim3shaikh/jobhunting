'use client';

import { useQuery } from '@tanstack/react-query';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { applicationsApi } from '@/lib/api';
import { formatStatus, getStatusColor } from '@/lib/utils';
import { ClipboardList } from 'lucide-react';

export default function ApplicationsPage() {
  const { data: applications = [], isLoading } = useQuery({
    queryKey: ['applications'],
    queryFn: async () => {
      try {
        const res = await applicationsApi.list();
        return Array.isArray(res.data) ? res.data : [];
      } catch {
        return [];
      }
    },
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Applications</h1>
        <p className="text-muted-foreground">Track your submitted applications, approvals, and interview stages.</p>
      </div>

      <div className="space-y-4">
        {isLoading ? (
          <p className="text-sm text-muted-foreground">Loading applications...</p>
        ) : applications.length === 0 ? (
          <Card>
            <CardContent className="py-10 text-center text-muted-foreground">
              <ClipboardList className="mx-auto mb-2 h-8 w-8 opacity-50" />
              No applications yet.
            </CardContent>
          </Card>
        ) : (
          applications.map((app: any) => (
            <Card key={app.id}>
              <CardHeader className="flex flex-row items-start justify-between gap-4 space-y-0">
                <div>
                  <CardTitle className="text-lg">{app.job?.title || `Application #${app.id}`}</CardTitle>
                  <CardDescription>{app.job?.company || 'Application record'}</CardDescription>
                </div>
                <Badge className={getStatusColor(app.status || 'draft')}>
                  {formatStatus(app.status || 'draft')}
                </Badge>
              </CardHeader>
            </Card>
          ))
        )}
      </div>
    </div>
  );
}
