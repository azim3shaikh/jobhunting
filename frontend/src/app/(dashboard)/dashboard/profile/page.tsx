'use client';

import { useState, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Badge } from '@/components/ui/badge';
import { profileApi } from '@/lib/api';
import { toast } from '@/hooks/use-toast';
import { User, Plus, Trash2, Save } from 'lucide-react';

export default function ProfilePage() {
  const queryClient = useQueryClient();
  const [fullName, setFullName] = useState('');
  const [headline, setHeadline] = useState('');
  const [location, setLocation] = useState('');
  const [summary, setSummary] = useState('');
  const [newSkill, setNewSkill] = useState('');

  const { data: profile, isLoading } = useQuery({
    queryKey: ['profile'],
    queryFn: async () => {
      try {
        const res = await profileApi.get();
        return res.data;
      } catch {
        return null;
      }
    },
  });

  const { data: skills = [] } = useQuery({
    queryKey: ['profile-skills'],
    queryFn: async () => {
      try {
        const res = await profileApi.listSkills();
        return Array.isArray(res.data) ? res.data : [];
      } catch {
        return [];
      }
    },
  });

  useEffect(() => {
    if (profile) {
      setFullName(profile.full_name || '');
      setHeadline(profile.headline || '');
      setLocation(profile.location || '');
      setSummary(profile.summary || '');
    }
  }, [profile]);

  const saveMutation = useMutation({
    mutationFn: () =>
      profileApi.update({
        full_name: fullName,
        headline,
        location,
        summary,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['profile'] });
      toast({ title: 'Profile saved', description: 'Your profile details have been updated.' });
    },
    onError: () => {
      toast({ variant: 'destructive', title: 'Save failed', description: 'Could not update profile.' });
    },
  });

  const addSkillMutation = useMutation({
    mutationFn: (skill_name: string) =>
      profileApi.createSkill({ skill_name, category: 'technical', proficiency: 'intermediate' }),
    onSuccess: () => {
      setNewSkill('');
      queryClient.invalidateQueries({ queryKey: ['profile-skills'] });
      toast({ title: 'Skill added' });
    },
    onError: () => {
      toast({ variant: 'destructive', title: 'Could not add skill' });
    },
  });

  const deleteSkillMutation = useMutation({
    mutationFn: (id: string) => profileApi.deleteSkill(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['profile-skills'] });
    },
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Profile</h1>
        <p className="text-muted-foreground">Manage your candidate profile and skills for AI job matching.</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <User className="h-5 w-5" />
            Basic Information
          </CardTitle>
          <CardDescription>Keep your details up to date for better job recommendations.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {isLoading ? (
            <p className="text-sm text-muted-foreground">Loading profile...</p>
          ) : (
            <>
              <div className="grid gap-4 md:grid-cols-2">
                <div className="space-y-2">
                  <Label htmlFor="fullName">Full Name</Label>
                  <Input id="fullName" value={fullName} onChange={(e) => setFullName(e.target.value)} placeholder="Your name" />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="location">Location</Label>
                  <Input id="location" value={location} onChange={(e) => setLocation(e.target.value)} placeholder="City, Country or Remote" />
                </div>
              </div>
              <div className="space-y-2">
                <Label htmlFor="headline">Headline</Label>
                <Input id="headline" value={headline} onChange={(e) => setHeadline(e.target.value)} placeholder="e.g. Senior Full-Stack Engineer" />
              </div>
              <div className="space-y-2">
                <Label htmlFor="summary">Professional Summary</Label>
                <textarea
                  id="summary"
                  rows={4}
                  value={summary}
                  onChange={(e) => setSummary(e.target.value)}
                  placeholder="Brief summary of your experience and goals..."
                  className="flex w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                />
              </div>
              <Button onClick={() => saveMutation.mutate()} disabled={saveMutation.isPending}>
                <Save className="mr-2 h-4 w-4" />
                {saveMutation.isPending ? 'Saving...' : 'Save Changes'}
              </Button>
            </>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Skills</CardTitle>
          <CardDescription>Skills used to calculate your job match score.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <form
            className="flex gap-2"
            onSubmit={(e) => {
              e.preventDefault();
              if (newSkill.trim()) addSkillMutation.mutate(newSkill.trim());
            }}
          >
            <Input value={newSkill} onChange={(e) => setNewSkill(e.target.value)} placeholder="Add a skill (e.g. TypeScript, Python)" />
            <Button type="submit" disabled={addSkillMutation.isPending}>
              <Plus className="mr-1 h-4 w-4" />
              Add
            </Button>
          </form>
          <div className="flex flex-wrap gap-2">
            {skills.length === 0 ? (
              <p className="text-sm text-muted-foreground">No skills added yet.</p>
            ) : (
              skills.map((skill: any) => (
                <Badge key={skill.id} variant="secondary" className="flex items-center gap-1 py-1 px-3">
                  {skill.skill_name}
                  <button
                    type="button"
                    onClick={() => deleteSkillMutation.mutate(skill.id)}
                    className="ml-1 text-muted-foreground hover:text-destructive"
                    aria-label={`Remove ${skill.skill_name}`}
                  >
                    <Trash2 className="h-3 w-3" />
                  </button>
                </Badge>
              ))
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
