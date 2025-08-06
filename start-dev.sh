#!/bin/bash

# Quick Development Start
# This is a convenience script that runs the development helper

echo "🚀 Starting AI Mobile App Backend Development Environment..."
echo "📁 Using scripts from development_helper/ folder"
echo ""

cd development_helper
./docker-start.sh "$@"