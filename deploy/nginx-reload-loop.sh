#!/bin/sh
# Выполняется официальным entrypoint образа nginx перед стартом сервера: фоновый цикл перезагрузки конфигурации.
(
  while :; do
    sleep 6h
    nginx -s reload
  done
) &
