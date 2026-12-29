while true; do ps aux | grep "film.py" | grep -v -E "grep|timeout" | awk '{printf "%s %.1fG  ", $13,$6/1e6}'; free -m | awk 'NR==2{print "used",$3}'; sleep 5; done
