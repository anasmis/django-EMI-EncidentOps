from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import role_required

from .forms import ArticleForm
from .models import Article


@login_required
def article_list(request):
    q = request.GET.get("q", "").strip()
    articles = Article.objects.filter(is_published=True).select_related("category")
    if q:
        articles = articles.filter(
            Q(title__icontains=q)
            | Q(content__icontains=q)
            | Q(keywords__icontains=q)
        )
    return render(
        request, "knowledge_base/list.html", {"articles": articles, "q": q}
    )


@login_required
def article_detail(request, slug):
    article = get_object_or_404(Article, slug=slug, is_published=True)
    Article.objects.filter(pk=article.pk).update(views=F("views") + 1)
    return render(request, "knowledge_base/detail.html", {"article": article})


@login_required
@role_required("admin", "technician")
def article_create(request):
    if request.method == "POST":
        form = ArticleForm(request.POST)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.save()
            messages.success(request, "Article publié.")
            return redirect(article.get_absolute_url())
    else:
        form = ArticleForm()
    return render(
        request,
        "knowledge_base/form.html",
        {"form": form, "title": "Nouvel article"},
    )


@login_required
@role_required("admin", "technician")
def article_edit(request, slug):
    article = get_object_or_404(Article, slug=slug)
    if request.method == "POST":
        form = ArticleForm(request.POST, instance=article)
        if form.is_valid():
            form.save()
            messages.success(request, "Article mis à jour.")
            return redirect(article.get_absolute_url())
    else:
        form = ArticleForm(instance=article)
    return render(
        request,
        "knowledge_base/form.html",
        {"form": form, "title": "Modifier l'article"},
    )
