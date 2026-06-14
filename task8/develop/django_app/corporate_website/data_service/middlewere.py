class VisitLogMiddleware(MiddlewareMixin):
    """Собирает все посещения сайта"""
    
    def process_request(self, request):
        # Получаем реальный IP
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        
        # Сохраняем лог
        VisitLog.objects.create(
            ip_address=ip,
            user_agent=request.META.get('HTTP_USER_AGENT', '')[:500],
            path=request.path,
            method=request.method,
            session_key=request.session.session_key,
            referer=request.META.get('HTTP_REFERER', ''),
            is_authenticated=request.user.is_authenticated
        )
        
        return None