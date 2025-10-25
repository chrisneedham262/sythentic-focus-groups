import json
from django.shortcuts import render
from django.contrib import messages
from django.db.models import Avg, Count
from .forms import StimulusForm, AdFocusGroupForm, BulkAdFocusGroupForm, EnhancedStimulusForm
from .prompt import build_prompt, build_ad_focus_group_prompt, call_llm
from .models import Run, AdFocusGroup, Persona


def home_view(request):
    return render(request, 'home.html')


def focus_group_view(request):
    result = None
    error = None

    if request.method == 'POST':
        form = EnhancedStimulusForm(request.POST)
        if form.is_valid():
            stimulus = form.cleaned_data['stimulus']
            environment = form.cleaned_data['environment']
            custom_environment = form.cleaned_data['custom_environment']
            persona = form.cleaned_data['persona']
            
            # Get persona key from the persona object
            persona_key = persona.name.lower().replace(' ', '_')
            prompt = build_enhanced_prompt(stimulus, environment, persona_key, custom_environment)
            
            try:
                raw_response = call_llm(prompt)
                result = json.loads(raw_response)
                Run.objects.create(stimulus=stimulus, raw_response=result)
            except Exception as e:
                error = f"LLM error: {str(e)}"
        else:
            error = "Invalid input."
    else:
        form = EnhancedStimulusForm()

    return render(request, 'focus_group.html', {
        'form': form,
        'result': result,
        'error': error
    })


def run_history(request):
    runs = Run.objects.all().order_by('-created_at')[:10]
    return render(request, 'focus_group_history.html', {'runs': runs})

# New AdFocusGroup views
def ad_focus_group_view(request):
    result = None
    results = []
    error = None
    errors = []
    form_type = request.POST.get('form_type', 'single')  # Track which form was submitted
    
    if request.method == 'POST':
        if form_type == 'single':
            form = AdFocusGroupForm(request.POST)
            bulk_form = BulkAdFocusGroupForm()
            
            if form.is_valid():
                stimulus = form.cleaned_data['stimulus']
                persona = form.cleaned_data['persona']
                
                # Get persona key from the persona object
                persona_key = persona.name.lower().replace(' ', '_')
                prompt = build_ad_focus_group_prompt(stimulus, persona_key)
                
                try:
                    raw_response = call_llm(prompt)
                    result = json.loads(raw_response)
                    
                    # Create AdFocusGroup record with extracted scores
                    AdFocusGroup.objects.create(
                        stimulus=stimulus,
                        persona=persona,
                        clarity_score=result['scores']['clarity'],
                        relevance_score=result['scores']['relevance'],
                        motivation_score=result['scores']['motivation'],
                        overall_score=result['overall'],
                        raw_response=result
                    )
                    messages.success(request, f"Evaluation completed for {persona.name}!")
                except Exception as e:
                    error = f"LLM error: {str(e)}"
            else:
                error = "Invalid input."
                
        elif form_type == 'bulk':
            bulk_form = BulkAdFocusGroupForm(request.POST)
            form = AdFocusGroupForm()
            
            if bulk_form.is_valid():
                headlines_text = bulk_form.cleaned_data['headlines']
                persona = bulk_form.cleaned_data['persona']
                
                # Parse headlines - split by comma or newline
                headlines = []
                for line in headlines_text.split('\n'):
                    line = line.strip()
                    if ',' in line:
                        headlines.extend([h.strip() for h in line.split(',') if h.strip()])
                    elif line:
                        headlines.append(line)
                
                # Process each headline
                for headline in headlines:
                    if headline:
                        try:
                            persona_key = persona.name.lower().replace(' ', '_')
                            prompt = build_ad_focus_group_prompt(headline, persona_key)
                            raw_response = call_llm(prompt)
                            result_data = json.loads(raw_response)
                            
                            # Create AdFocusGroup record
                            AdFocusGroup.objects.create(
                                stimulus=headline,
                                persona=persona,
                                clarity_score=result_data['scores']['clarity'],
                                relevance_score=result_data['scores']['relevance'],
                                motivation_score=result_data['scores']['motivation'],
                                overall_score=result_data['overall'],
                                raw_response=result_data
                            )
                            
                            results.append({
                                'headline': headline,
                                'result': result_data,
                                'success': True
                            })
                            
                        except Exception as e:
                            errors.append(f"Error processing '{headline}': {str(e)}")
                            results.append({
                                'headline': headline,
                                'error': str(e),
                                'success': False
                            })
                
                messages.success(request, f"Processed {len([r for r in results if r['success']])} headlines successfully!")
            else:
                errors.append("Invalid form data.")
    else:
        form = AdFocusGroupForm()
        bulk_form = BulkAdFocusGroupForm()

    return render(request, 'ad_focus_group.html', {
        'form': form,
        'bulk_form': bulk_form,
        'result': result,
        'results': results,
        'error': error,
        'errors': errors
    })

def ad_focus_group_history(request):
    runs = AdFocusGroup.objects.select_related('persona').all().order_by('-created_at')[:20]
    return render(request, 'ad_focus_group_history.html', {'runs': runs})

def ad_focus_group_analytics(request):
    # Best performing stimuli across all personas
    best_stimuli = AdFocusGroup.objects.values('stimulus').annotate(
        avg_overall=Avg('overall_score'),
        avg_clarity=Avg('clarity_score'),
        avg_relevance=Avg('relevance_score'),
        avg_motivation=Avg('motivation_score'),
        count=Count('id')
    ).order_by('-avg_overall')[:10]
    
    # Performance by persona
    persona_performance = AdFocusGroup.objects.values('persona__name').annotate(
        avg_overall=Avg('overall_score'),
        count=Count('id')
    ).order_by('-avg_overall')
    
    # Overall statistics
    stats = AdFocusGroup.objects.aggregate(
        total_runs=Count('id'),
        avg_overall=Avg('overall_score'),
        avg_clarity=Avg('clarity_score'),
        avg_relevance=Avg('relevance_score'),
        avg_motivation=Avg('motivation_score')
    )
    
    return render(request, 'ad_focus_group_analytics.html', {
        'best_stimuli': best_stimuli,
        'persona_performance': persona_performance,
        'stats': stats
    })

def bulk_ad_focus_group_view(request):
    results = []
    errors = []
    
    if request.method == 'POST':
        form = BulkAdFocusGroupForm(request.POST)
        if form.is_valid():
            headlines_text = form.cleaned_data['headlines']
            persona = form.cleaned_data['persona']
            
            # Parse headlines - split by comma or newline
            headlines = []
            for line in headlines_text.split('\n'):
                line = line.strip()
                if ',' in line:
                    headlines.extend([h.strip() for h in line.split(',') if h.strip()])
                elif line:
                    headlines.append(line)
            
            # Process each headline
            for headline in headlines:
                if headline:
                    try:
                        persona_key = persona.name.lower().replace(' ', '_')
                        prompt = build_ad_focus_group_prompt(headline, persona_key)
                        raw_response = call_llm(prompt)
                        result = json.loads(raw_response)
                        
                        # Create AdFocusGroup record
                        AdFocusGroup.objects.create(
                            stimulus=headline,
                            persona=persona,
                            clarity_score=result['scores']['clarity'],
                            relevance_score=result['scores']['relevance'],
                            motivation_score=result['scores']['motivation'],
                            overall_score=result['overall'],
                            raw_response=result
                        )
                        
                        results.append({
                            'headline': headline,
                            'result': result,
                            'success': True
                        })
                        
                    except Exception as e:
                        errors.append(f"Error processing '{headline}': {str(e)}")
                        results.append({
                            'headline': headline,
                            'error': str(e),
                            'success': False
                        })
            
            messages.success(request, f"Processed {len([r for r in results if r['success']])} headlines successfully!")
        else:
            errors.append("Invalid form data.")
    else:
        form = BulkAdFocusGroupForm()
    
    return render(request, 'bulk_ad_focus_group.html', {
        'form': form,
        'results': results,
        'errors': errors
    })
